# Android QA Field Lab

A guided beginner portfolio project for Python-based Android diagnostic collection and manual mobile QA practice.

**Validation status:** Offline synthetic demo and automated tests only. Real Android device tests are NOT RUN. This project does not establish carrier field testing, 5G/LTE, RF measurement, QXDM, QPST, Shannon DM, XCAL, or XCAP experience. It was prepared with AI assistance; review and run it yourself before describing it in an interview.

## What it does
- Reads a bounded logcat snapshot from a selected, authorized Android device using ADB.
- Captures model and Android version, counts recognized log levels, and lists diagnostic candidates.
- Creates JSON and HTML reports. Escapes log content in HTML.
- Includes eight manual test cases, a bug report template, synthetic data, and automated tests.
- Requires Python 3.10+; no third-party Python packages.

## 1. Run the offline demo
From this project directory:
```sh
python3 qa_lab.py demo
python3 -m unittest discover -s tests -v
```
Open `runs/demo/report.html` in a browser. Expect seven parsed lines and three diagnostic candidates from **synthetic** data. These demonstrate the tool, not actual device failures. Repeated runs overwrite reports in the selected output directory.

## 2. Set up a real device
Install Google's official [SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools), add `adb` to PATH, and enable Developer options and USB debugging on your own Android phone. Accept the computer authorization prompt on the phone. An emulator can support app QA practice but cannot demonstrate real cellular network or RF behavior.

```sh
adb devices
python3 qa_lab.py collect --serial YOUR_DEVICE_SERIAL --out runs/session-01
```
Use the exact serial shown by `adb devices`. The collector reads model/version and up to 2,000 buffered log lines; it does not clear logs, change device settings, place calls, or modify radio configuration. Buffered logs may include events from before your test, so record timestamps.

If ADB is missing, unauthorized, offline, or times out, resolve that condition before repeating. The tool exits with an error when capture fails. ADB capture has been unit-tested using mocked subprocesses; it has not been validated against a physical phone in this project.

## 3. Complete the hands-on exercise
1. Choose an app and record its version, device, Android version, expected behavior, and test time.
2. Execute `test-cases.csv`; leave each case NOT RUN until you perform it.
3. Update status to PASS, FAIL, or BLOCKED with actual results and evidence.
4. For a reproducible issue, fill `docs/bug-report-template.md` and collect logs immediately afterward.
5. Review diagnostic candidates manually. Error counts are not pass/fail criteria and do not measure network quality.
6. Repeat after a fix or changed condition and record the retest result.

## Data handling
Real logs can contain personal identifiers, app content, and device information. `runs/` is ignored by Git. Reports also contain log text and are not automatically redacted. Keep device captures local; manually review and redact any evidence before sharing. Commit only the provided synthetic fixture. Do not publish bugreport archives or real logs by default.

## Learning topics
ADB client/device communication, logcat levels and timestamps, reproducible test cases, expected versus actual behavior, failure triage, Python subprocess handling, and regression checks. Study LTE/5G and SA/NSA separately; this lab does not implement or verify radio procedures or carrier certification.

## Official references
- [Android Debug Bridge](https://developer.android.com/tools/adb)
- [Logcat command-line tool](https://developer.android.com/tools/logcat)
- [Capture and read bug reports](https://developer.android.com/studio/debug/bug-report)

## Interview explanation
“This is an AI-assisted beginner portfolio lab. I can explain the Python collector, synthetic log parsing, reports, and manual test plan. My current validation is offline; I will claim hands-on device testing only after running and recording the real-device exercise.”
