# Wrap Guard decision report

- Source revision / live web build:
- Wrapper revision / intended package ID:
- Installed package/versionName/versionCode / candidate version:
- Asset strategy: hosted / bundled / unknown
- Change classification: web-only / bundled / native / mixed / unknown
- Rebuild required: yes / no / unknown — evidence:
- Test profile: device, Android, WebView, launcher, orientation, navigation mode, date

| Gate                                                           | Priority | PASS / FAIL / NOT TESTED / N/A | Evidence and next action |
| -------------------------------------------------------------- | -------- | ------------------------------ | ------------------------ |
| Exact source/head CI and hosted version                        | P0       | NOT TESTED                     |                          |
| Existing wrapper sync, actual resources and compile            | P0       | NOT TESTED                     |                          |
| Cold/warm launch, navigation, bars/insets                      | P0       | NOT TESTED                     |                          |
| Offline operation and cache isolation                          | P0       | NOT TESTED                     |                          |
| Physical device widgets / media / alarms (applicable features) | P0       | NOT TESTED                     |                          |
| Signed in-place upgrade and data retention                     | P0       | NOT TESTED                     |                          |
| Google Play declarations / pre-launch                          | P0       | NOT TESTED                     |                          |
| Other applicable regression checks                             | P1       | NOT TESTED                     |                          |

**Decision:** HOLD / GO FOR AUTHORIZED TESTING / GO FOR AUTHORIZED PRODUCTION.

For every N/A explain why it is outside the candidate's scope. For every failed or untested required gate, list the smallest next action. Record which CI and device evidence matches the actual candidate. A GO decision is not upload or release approval.
