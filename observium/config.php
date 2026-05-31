<?php

## Check https://docs.observium.org/config_options/ for documentation of possible settings

## It's recommended that settings are edited in the web interface at /settings/ on your observium installation.
## Authentication and Database settings must be hardcoded here because they need to work before you can reach the web-based configuration interface

// Database config
// --- This MUST be configured
$config['db_host']      = 'localhost';
$config['db_name']      = 'observium';
$config['db_user']      = 'observium';
$config['db_pass']      = '';

// Base directory
#$config['install_dir'] = "/opt/observium";

// Default snmp version
#$config['snmp']['version'] = "v2c";
// Snmp max repetition for faster requests
#$config['snmp']['max-rep'] = TRUE;
// Default snmp community list to use when adding/discovering
#$config['snmp']['community'] = [ "public" ];

// Authentication Model
#$config['auth_mechanism'] = "mysql";    // default, other options: ldap, http-auth, please see documentation for config help

// Enable alerter
#$config['poller-wrapper']['alerter'] = TRUE;

// Show or not disabled devices on major pages
#$config['web_show_disabled'] = FALSE;

// Set up a default alerter (email to a single address)
#$config['email']['default']        = "user@your-domain";
#$config['email']['from']           = "Observium <observium@your-domain>";

// End config.php

# Force minimum php memory 512M
$config['php_memory_limit_min'] = '512M';
$config['poller_modules']['unix-agent']                   = 1;

$config['alerts']['email']['enable'] = TRUE;
$config['alerts']['email']['default'] = 'vietpno3@gmail.com';

$config['email']['backend']       = 'smtp';
$config['email']['from']          = 'vietpno3@gmail.com';
$config['email']['from_name']     = 'Observium Monitoring';

$config['email']['smtp_host']     = 'smtp.gmail.com';
$config['email']['smtp_port']     = 587;
$config['email']['smtp_timeout']  = 10;
$config['email']['smtp_auth'] = true;
$config['email']['smtp_username'] = 'vietpno3@gmail.com';
$config['email']['smtp_password'] = '';

$config['email']['smtp_secure']   = 'tls';  // Có thể dùng 'ssl' nếu bạn dùng port 465


// Cấu hình Telegram
$config['alerts']['telegram']['enable'] = TRUE;
$config['alerts']['telegram']['bot_token'] = '';
$config['alerts']['telegram']['chat_id'] = '';

$config['show_services'] = 1;