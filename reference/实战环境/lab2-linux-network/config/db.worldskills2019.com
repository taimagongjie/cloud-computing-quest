$TTL 86400
@   IN  SOA ns.worldskills2019.com. admin.worldskills2019.com. (
        2019100101 ; Serial
        3600       ; Refresh
        1800       ; Retry
        604800     ; Expire
        86400 )    ; Minimum
@   IN  NS  ns.worldskills2019.com.
ns  IN  A   172.18.0.10
www IN  A   172.18.0.20
time IN A   172.18.0.10
@   IN  A   172.18.0.10
