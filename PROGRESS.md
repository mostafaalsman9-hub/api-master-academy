# API MASTER ACADEMY - build progress (internal notes)

Done + verified (host):
- backend/: FastAPI (auth/JWT refresh rotation, reset codes, sync merge, content CRUD, admin, AI proxy, rate limit, CORS), 14 pytest tests pass, admin web dashboard (backend/static/admin.html), Dockerfile, render.yaml.
- app/src/main/python/runner.py: Python playground runner, verified on host Python 3.10 (timeout, input, errors, blocked modules).
- content/: builder + validator (content/build_content.py). Stage s1 (8 lessons) written + validated.
- Android toolchain works in sandbox (JDK17 ~/sdk, SDK ~/sdk/android, Gradle ~/sdk/gradle-8.7, source ~/env.sh). Build with setsid nohup gradle --no-daemon --no-watch-fs assembleDebug (5+ min).

TODO:
- content stages s2..s10 (lessons >=3 quiz each, in content/src/sN.py using h.py helpers), projects.py (10 projects), challenges.py (>=14 daily challenges with solution+expect), then python3 content/build_content.py
- compile app, fix errors, JVM unit tests for Logic.kt (app/src/test), emulator-free checks
- release signing (keystore passphrase in vault, encrypted keystore in private keys repo), versioned APK as GitHub Release, README
- host/deploy decision for backend (needs user account on a free host) + final report
