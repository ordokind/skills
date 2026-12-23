# Recovery

- No device or unauthorized/offline status: inspect cable, phone authorization,
  USB permissions and host ADB access. A sandbox can hide the host server.
  Do not reset shared ADB sessions automatically.
- Empty tree or custom view: use a screenshot in a private directory.
  Inspect only the relevant region. Dynamic content, a clock tick or a transition
  may invalidate the full-frame digest. Refresh once, then stop if unstable.
  Never bypass a protected window.
- Missing, changed or expired reference: refresh and locate the target again.
  The observation and injection are separate ADB calls. Avoid concurrent operators.
- Nonzero exit after a timeout or failed readback: inspect the current screen
  before another action. Never replay a potentially completed submission.
- After abrupt paste interruption inspect the device's ADB forwards and temporary
  android-control jar. Clean up only artifacts attributable to this invocation.
