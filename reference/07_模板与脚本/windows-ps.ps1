# Windows Server 2019 快速配置脚本 (Module B)
# 安装 AD DS
Install-WindowsFeature AD-Domain-Services,DNS,DHCP -IncludeManagementTools

# 创建域 (在 W-DC 上运行)
Install-ADDSForest -DomainName "WorldSkills2019.com" -SafeModeAdministratorPassword (ConvertTo-SecureString "Skills39" -AsPlainText -Force) -Force

# 批量创建 IT 用户
1..20 | ForEach-Object {
    $i = "{0:D3}" -f $_
    New-ADUser -Name "it$i" -SamAccountName "it$i" -UserPrincipalName "it$i@WorldSkills2019.com" `
        -AccountPassword (ConvertTo-SecureString "Skills39" -AsPlainText -Force) -Enabled $true
    Add-ADGroupMember -Identity "Administrators" -Members "it$i"
}

# DHCP 作用域
Add-DhcpServerv4Scope -Name "WSC-CLIENT" -StartRange 192.168.0.10 -EndRange 192.168.0.50 -SubnetMask 255.255.255.0
Set-DhcpServerv4OptionValue -ScopeId 192.168.0.0 -Router 192.168.0.254 -DnsServer 192.168.0.1

# CA (在 W-SRV 上)
Install-WindowsFeature ADCS-Cert-Authority,ADCS-Web-Enrollment -IncludeManagementTools
Install-AdcsCertificationAuthority -CAType EnterpriseRootCA -Force
