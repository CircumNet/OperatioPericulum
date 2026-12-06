# Security model

## Production
- Prove wallet ownership using chain-appropriate nonce-based, domain-bound signatures.
- Verify signatures server-side; expire and consume each nonce once.
- Wallet connection does not imply token-spending permission.
- Show exact network, contract, amount, and method before any claim transaction.
- Avoid unlimited approvals; explain and minimize any required allowance.
- Never request seed phrases, private keys, exchange passwords, or OTPs.
- Never automatically resubmit after a rejected signature.
- Use allowlisted withdrawal destinations and independent approval.

## Controlled research
The lab endpoint simulates signature rejections without contacting a wallet. Extend with synthetic EIP-712
payloads, mock wallet adapters, local test-chain forks, and static-analysis fixtures. Do not test against
third-party visitors or live wallets.

## Threat controls
RPC integrity: chain-ID checks and provider comparison. Replay: random one-time nonce and expiry.
Address poisoning: verified address book and full address display. Malicious contracts: allowlist,
bytecode review, transaction simulation. API abuse: auth, quotas, rate limits. Admin compromise:
MFA/passkeys, least privilege, maker-checker. Secrets: secret manager and rotation.
