package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"net/http"
	"os"
	"os/signal"
	"path/filepath"
	"strconv"
	"sync"
	"sync/atomic"
	"syscall"
	"time"

	_ "github.com/go-sql-driver/mysql"
)

type Config struct {
	Port             int    `json:"port"`
	MaxConcurrency   int    `json:"maxConcurrency"`
	QueueSize        int    `json:"queueSize"`
	WorkDelayMS      int    `json:"workDelayMs"`
	CacheDelayMS     int    `json:"cacheDelayMs"`
	MySQLDSN         string `json:"mysqlDsn"`
	LogPath          string `json:"logPath"`
	InstanceID       string `json:"instanceId"`
	AvailabilityZone string `json:"availabilityZone"`
}

type Metrics struct {
	Instance  string `json:"instance"`
	AZ        string `json:"az"`
	Active    int64  `json:"active"`
	Queued    int64  `json:"queued"`
	Total     int64  `json:"total"`
	CacheHit  int64  `json:"cache_hit"`
	CacheMiss int64  `json:"cache_miss"`
	Status503 int64  `json:"status_503"`
	LogErrors int64  `json:"log_errors"`
	DB        string `json:"db"`
	UptimeSec int64  `json:"uptime_sec"`
}

var (
	cfg       Config
	db        *sql.DB
	slots     chan struct{}
	queue     chan struct{}
	active    int64
	queued    int64
	total     int64
	cacheHit  int64
	cacheMiss int64
	status503 int64
	logErrors int64
	started   = time.Now()
	logMu     sync.Mutex
)

func loadConfig(path string) error {
	data, err := os.ReadFile(path)
	if err != nil {
		return err
	}
	if err := json.Unmarshal(data, &cfg); err != nil {
		return err
	}
	if v := os.Getenv("INSTANCE_ID"); v != "" {
		cfg.InstanceID = v
	}
	if v := os.Getenv("AZ"); v != "" {
		cfg.AvailabilityZone = v
	}
	if cfg.Port <= 0 {
		cfg.Port = 80
	}
	if cfg.MaxConcurrency <= 0 {
		cfg.MaxConcurrency = 5
	}
	if cfg.QueueSize < 0 {
		cfg.QueueSize = 20
	}
	if cfg.WorkDelayMS <= 0 {
		cfg.WorkDelayMS = 1500
	}
	if cfg.CacheDelayMS <= 0 {
		cfg.CacheDelayMS = 40
	}
	return nil
}

func initDatabase() {
	var err error
	db, err = sql.Open("mysql", cfg.MySQLDSN)
	if err != nil {
		log.Printf("database open failed: %v", err)
		return
	}
	db.SetMaxOpenConns(25)
	db.SetMaxIdleConns(10)
	db.SetConnMaxLifetime(3 * time.Minute)
	for i := 0; i < 30; i++ {
		ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
		err = db.PingContext(ctx)
		cancel()
		if err == nil {
			_, err = db.Exec(`CREATE TABLE IF NOT EXISTS RdsKillsTest(id VARCHAR(255), value VARCHAR(255))`)
			if err == nil {
				log.Printf("database ready")
				return
			}
		}
		log.Printf("waiting for database: %v", err)
		time.Sleep(2 * time.Second)
	}
}

func dbState() string {
	if db == nil {
		return "down"
	}
	ctx, cancel := context.WithTimeout(context.Background(), 1500*time.Millisecond)
	defer cancel()
	if err := db.PingContext(ctx); err != nil {
		return "down"
	}
	return "up"
}

func writeLog(r *http.Request, status int, cache string, elapsed time.Duration) {
	entry := map[string]any{
		"time": time.Now().UTC().Format(time.RFC3339), "instance": cfg.InstanceID,
		"az": cfg.AvailabilityZone, "path": r.URL.RequestURI(), "status": status,
		"cache": cache, "latency_ms": elapsed.Milliseconds(), "remote": r.RemoteAddr,
	}
	data, _ := json.Marshal(entry)
	logMu.Lock()
	defer logMu.Unlock()
	if err := os.MkdirAll(filepath.Dir(cfg.LogPath), 0755); err != nil {
		atomic.AddInt64(&logErrors, 1)
		return
	}
	f, err := os.OpenFile(cfg.LogPath, os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0644)
	if err != nil {
		atomic.AddInt64(&logErrors, 1)
		return
	}
	defer f.Close()
	if _, err := f.Write(append(data, '\n')); err != nil {
		atomic.AddInt64(&logErrors, 1)
	}
}

func process(w http.ResponseWriter, r *http.Request) {
	begin := time.Now()
	key := r.URL.Query().Get("key")
	if key == "" {
		key = "default"
	}
	cache := "BYPASS"
	value := ""
	workDelay := cfg.WorkDelayMS
	if rawDelay := r.URL.Query().Get("delay"); rawDelay != "" {
		if parsed, err := strconv.Atoi(rawDelay); err == nil && parsed >= 0 && parsed <= 5000 {
			workDelay = parsed
		}
	}
	if dbState() == "up" {
		ctx, cancel := context.WithTimeout(r.Context(), 3*time.Second)
		err := db.QueryRowContext(ctx, "SELECT value FROM RdsKillsTest WHERE id=? LIMIT 1", key).Scan(&value)
		cancel()
		if err == nil {
			cache = "HIT"
			atomic.AddInt64(&cacheHit, 1)
			time.Sleep(time.Duration(cfg.CacheDelayMS) * time.Millisecond)
		} else {
			cache = "MISS"
			atomic.AddInt64(&cacheMiss, 1)
			time.Sleep(time.Duration(workDelay) * time.Millisecond)
			value = fmt.Sprintf("computed:%s:%d", key, time.Now().UnixNano())
			ctx, cancel = context.WithTimeout(context.Background(), 3*time.Second)
			_, _ = db.ExecContext(ctx, "INSERT INTO RdsKillsTest(id,value) VALUES(?,?)", key, value)
			cancel()
		}
	} else {
		time.Sleep(time.Duration(workDelay) * time.Millisecond)
	}
	w.Header().Set("Content-Type", "text/plain; charset=utf-8")
	w.Header().Set("X-Instance-Id", cfg.InstanceID)
	w.Header().Set("X-AZ", cfg.AvailabilityZone)
	w.Header().Set("X-Cache", cache)
	w.WriteHeader(http.StatusOK)
	fmt.Fprintf(w, "status=200\ninstance=%s\naz=%s\ncache=%s\nkey=%s\nlatency_ms=%d\nvalue=%s\n", cfg.InstanceID, cfg.AvailabilityZone, cache, key, time.Since(begin).Milliseconds(), value)
	writeLog(r, http.StatusOK, cache, time.Since(begin))
}

func acquire(w http.ResponseWriter, r *http.Request) bool {
	select {
	case slots <- struct{}{}:
		return true
	default:
	}
	select {
	case queue <- struct{}{}:
		atomic.AddInt64(&queued, 1)
		defer func() { <-queue; atomic.AddInt64(&queued, -1) }()
		select {
		case slots <- struct{}{}:
			return true
		case <-time.After(15 * time.Second):
			return false
		case <-r.Context().Done():
			return false
		}
	default:
		return false
	}
}

func handler(w http.ResponseWriter, r *http.Request) {
	atomic.AddInt64(&total, 1)
	if !acquire(w, r) {
		atomic.AddInt64(&status503, 1)
		w.Header().Set("X-Instance-Id", cfg.InstanceID)
		w.Header().Set("X-AZ", cfg.AvailabilityZone)
		w.Header().Set("X-Cache", "OVERLOAD")
		w.WriteHeader(http.StatusServiceUnavailable)
		fmt.Fprintf(w, "status=503\ninstance=%s\naz=%s\nreason=concurrency or queue limit reached\n", cfg.InstanceID, cfg.AvailabilityZone)
		writeLog(r, http.StatusServiceUnavailable, "OVERLOAD", 0)
		return
	}
	defer func() { <-slots }()
	atomic.AddInt64(&active, 1)
	defer atomic.AddInt64(&active, -1)
	process(w, r)
}

func health(w http.ResponseWriter, _ *http.Request) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	_ = json.NewEncoder(w).Encode(map[string]any{"status": "ok", "instance": cfg.InstanceID, "az": cfg.AvailabilityZone, "db": dbState()})
}

func metrics(w http.ResponseWriter, _ *http.Request) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	_ = json.NewEncoder(w).Encode(Metrics{cfg.InstanceID, cfg.AvailabilityZone, atomic.LoadInt64(&active), atomic.LoadInt64(&queued), atomic.LoadInt64(&total), atomic.LoadInt64(&cacheHit), atomic.LoadInt64(&cacheMiss), atomic.LoadInt64(&status503), atomic.LoadInt64(&logErrors), dbState(), int64(time.Since(started).Seconds())})
}

func main() {
	configPath := flag.String("config", "/opt/gameday/server.json", "server config file")
	flag.Parse()
	if err := loadConfig(*configPath); err != nil {
		log.Fatal(err)
	}
	slots = make(chan struct{}, cfg.MaxConcurrency)
	queue = make(chan struct{}, cfg.QueueSize)
	go initDatabase()
	mux := http.NewServeMux()
	mux.HandleFunc("/", handler)
	mux.HandleFunc("/health", health)
	mux.HandleFunc("/metrics", metrics)
	server := &http.Server{Addr: fmt.Sprintf(":%d", cfg.Port), Handler: mux, ReadHeaderTimeout: 5 * time.Second}
	go func() {
		log.Printf("GameDay Server started instance=%s az=%s port=%d max=%d queue=%d", cfg.InstanceID, cfg.AvailabilityZone, cfg.Port, cfg.MaxConcurrency, cfg.QueueSize)
		if err := server.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			log.Fatal(err)
		}
	}()
	stop := make(chan os.Signal, 1)
	signal.Notify(stop, syscall.SIGINT, syscall.SIGTERM)
	<-stop
	ctx, cancel := context.WithTimeout(context.Background(), 8*time.Second)
	defer cancel()
	_ = server.Shutdown(ctx)
	if db != nil {
		_ = db.Close()
	}
}
