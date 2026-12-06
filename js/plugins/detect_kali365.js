module.exports = {
  name: 'detect_kali365',
  run(args, inputData) {
    if (!inputData) throw new Error('Requires input. Usage: secplat plugin detect_kali365 --file <logs.json>');
    let logs = JSON.parse(inputData);
    if (!Array.isArray(logs)) logs = [logs];
    const alerts = [];
    logs.forEach(log => {
      if (log.event === 'UserLoggedIn' && log.authenticationProtocol === 'deviceCode') {
        alerts.push({ rule: 'KALI365_DEVICE_CODE_AUTH', severity: 'high', description: `Device code auth for ${log.userPrincipalName}`, evidence: log });
      }
      const badUAs = ['kali365-live', 'python-requests'];
      const ua = (log.userAgent || '').toLowerCase();
      if (badUAs.some(bad => ua.includes(bad))) {
        alerts.push({ rule: 'KALI365_SUSPICIOUS_UA', severity: 'critical', description: `Kali365 UA detected: ${log.userAgent}`, evidence: log });
      }
      if (log.operation === 'New-InboxRule' && log.parameters) {
        const params = log.parameters.toLowerCase();
        if (params.includes('delete') || params.includes('rss')) {
          alerts.push({ rule: 'KALI365_INBOX_PERSISTENCE', severity: 'critical', description: `Suspicious inbox rule by ${log.userId}`, evidence: log });
        }
      }
    });
    return alerts.length === 0 ? { status: 'clean' } : { status: 'alert', findings: alerts };
  }
};
