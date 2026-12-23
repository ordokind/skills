# ADB operations

Use [platform-tools](https://developer.android.com/tools/adb). Check USB debugging and accept
the computer key only on a trusted host with the device owner's approval.
Bind each call to the selected serial.

- Open settings for a neutral test with `adb -s "$serial" shell am start -W -a android.settings.SETTINGS`.
- Locate an installed app using `adb -s "$serial" shell pm list packages FILTER`.
  Resolve its launcher with `adb -s "$serial" shell cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER PACKAGE`.
  Verify the component and start with `adb -s "$serial" shell am start -W -n PACKAGE/ACTIVITY`.
  Use only verified package/component literals. Inspect a fresh snapshot before tapping.
- For authorized debugging, scope logs with `adb -s "$serial" logcat --pid=PID -d -t 100`.
  Redact private values. Check destinations before `push LOCAL REMOTE`, `pull REMOTE LOCAL`
  or `install FILE.apk`. Verify the result on the device.
- Keep USB by default. For requested wireless use Android 11+ system pairing on trusted networks.
  On older devices use legacy TCP only by explicit request, then restore USB with
  `adb -s "$serial" usb` and check the USB transport.
