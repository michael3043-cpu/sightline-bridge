@michael3043-cpu SIGHTLINE BRIDGE EVIDENCE DIGEST 2026-12-27T15:19:23

===== STATUS.json =====
{
  "operator": "v61",
  "ts": "2026-12-27T15:19:23",
  "cycle": 8,
  "done": [
    "feature-status",
    "feeder-restore",
    "frontend-import-ui"
  ],
  "parked": [
    "backend-tests",
    "cargo-check",
    "cargo-test-proof"
  ],
  "attempts": {
    "feeder-restore": 1,
    "cargo-check": 24,
    "backend-tests": 24,
    "cargo-test-proof": 24,
    "frontend-import-ui": 1,
    "feature-status": 1
  },
  "packs_done": []
}

===== PHASE-REPORT.md =====
# Sightline v61 cycle 8 2026-12-27T15:17:49
Gates parked for human: feeder spending, credentials, live money, signing, merge

- feeder-restore: SKIP already PASS 2026-12-27T14:47:26
- cargo-check: FAIL attempt 1
```
exit=101
stdout:

stderr:
    Checking sightline v0.20.3 (C:\Users\micha\Documents\GitHub\sightline\src-tauri)
error[E0433]: cannot find `__tauri_command_name_app_diagnostics` in `db`
  --> src\lib.rs:36:25
   |
36 | ...er(tauri::generate_handler![check_and_install_update, db::db_status, db::db_backup, db::records_migrate, db::records_action, db::records_export, db::db_integrity, db::records_import_preview, db::records_import_apply, db::app_diagnostics])
   |       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ could not find `__tauri_command_name_app_diagnostics` in `db`
   |
   = note: this error originates in the macro `tauri::generate_handler` (in Nightly builds, run with -Z macro-backtrace for more info)

error[E0433]: cannot find `__cmd__app_diagnostics` in `db`
  --> src\lib.rs:36:243
   |
36 | ...w, db::records_import_apply, db::app_diagnostics])
   |                                     ^^^^^^^^^^^^^^^ could not find `__cmd__app_diagnostics` in `db`

For more information about this error, try `rustc --explain E0433`.
error: could not compile `sightline` (lib) due to 2 previous errors

```
- cargo-check: FAIL attempt 2
```
exit=101
stdout:

stderr:
    Checking sightline v0.20.3 (C:\Users\micha\Documents\GitHub\sightline\src-tauri)
error[E0433]: cannot find `__tauri_command_name_app_diagnostics` in `db`
  --> src\lib.rs:36:25
   |
36 | ...er(tauri::generate_handler![check_and_install_update, db::db_status, db::db_backup, db::records_migrate, db::records_action, db::records_export, db::db_integrity, db::records_import_preview, db::records_import_apply, db::app_diagnostics])
   |       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ could not find `__tauri_command_name_app_diagnostics` in `db`
   |
   = note: this error originates in the macro `tauri::generate_handler` (in Nightly builds, run with -Z macro-backtrace for more info)

error[E0433]: cannot find `__cmd__app_diagnostics` in `db`
  --> src\lib.rs:36:243
   |
36 | ...w, db::records_import_apply, db::app_diagnostics])
   |                                     ^^^^^^^^^^^^^^^ could not find `__cmd__app_diagnostics` in `db`

For more information about this error, try `rustc --explain E0433`.
error: could not compile `sightline` (lib) due to 2 previous errors

```
- cargo-check: FAIL attempt 3
```
exit=101
stdout:

stderr:
    Checking sightline v0.20.3 (C:\Users\micha\Documents\GitHub\sightline\src-tauri)
error[E0433]: cannot find `__tauri_command_name_app_diagnostics` in `db`
  --> src\lib.rs:36:25
   |
36 | ...er(tauri::generate_handler![check_and_install_update, db::db_status, db::db_backup, db::records_migrate, db::records_action, db::records_export, db::db_integrity, db::records_import_preview, db::records_import_apply, db::app_diagnostics])
   |       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ could not find `__tauri_command_name_app_diagnostics` in `db`
   |
   = note: this error originates in the macro `tauri::generate_handler` (in Nightly builds, run with -Z macro-backtrace for more info)

error[E0433]: cannot find `__cmd__app_diagnostics` in `db`
  --> src\lib.rs:36:243
   |
36 | ...w, db::records_import_apply, db::app_diagnostics])
   |                                     ^^^^^^^^^^^^^^^ could not find `__cmd__app_diagnostics` in `db`

For more information about this error, try `rustc --explain E0433`.
error: could not compile `sightline` (lib) due to 2 previous errors

```
- cargo-check: PARKED after 3 attempts, continuing to next task
- backend-tests: FAIL attempt 1
```

   |       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ could not find `__tauri_command_name_app_diagnostics` in `db`
   |
   = note: this error originates in the macro `tauri::generate_handler` (in Nightly builds, run with -Z macro-backtrace for more info)

error[E0433]: cannot find `__cmd__app_diagnostics` in `db`
  --> src\lib.rs:36:243
   |
36 | ...w, db::records_import_apply, db::app_diagnostics])
   |                                     ^^^^^^^^^^^^^^^ could not find `__cmd__app_diagnostics` in `db`

error[E0425]: cannot find value `TEST_COUNTER` in this scope
    --> src\db.rs:1128:108
     |
1128 | ...ightline_meta_{}_{}.db", std::process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                                 ^^^^^^^^^^^^ not found in this scope
     |
note: static `crate::db::tests::TEST_COUNTER` exists but is inaccessible
    --> src\db.rs:39:5
     |
  39 |     static TEST_COUNTER: AtomicU64 = AtomicU64::new(0);
     |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ not accessible

error[E0433]: cannot find type `Ordering` in this scope
    --> src\db.rs:1128:134
     |
1128 | ...:process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                              ^^^^^^^^ use of undeclared type `Ordering`
     |
help: consider importing one of these enums
     |
 514 +     use std::cmp::Ordering;
     |
 514 +     use std::sync::atomic::Ordering;
     |

error[E0425]: cannot find value `TEST_COUNTER` in this scope
    --> src\db.rs:1243:106
     |
1243 | ..."sightline_bk_{}_{}.db", std::process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                                 ^^^^^^^^^^^^ not found in this scope
     |
note: static `crate::db::tests::TEST_COUNTER` exists but is inaccessible
    --> src\db.rs:39:5
     |
  39 |     static TEST_COUNTER: AtomicU64 = AtomicU64::new(0);
     |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ not accessible

error[E0433]: cannot find type `Ordering` in this scope
    --> src\db.rs:1243:132
     |
1243 | ...:process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                              ^^^^^^^^ use of undeclared type `Ordering`
     |
help: consider importing one of these enums
     |
 514 +     use std::cmp::Ordering;
     |
 514 +     use std::sync::atomic::Ordering;
     |

For more information about this error, try `rustc --explain E0433`.
error: could not compile `sightline` (lib) due to 2 previous errors
warning: build failed, waiting for other jobs to finish...
Some errors have detailed explanations: E0425, E0428, E0433.
For more information about an error, try `rustc --explain E0425`.
error: could not compile `sightline` (lib test) due to 7 previous errors

```
- backend-tests: FAIL attempt 2
```

   |       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ could not find `__tauri_command_name_app_diagnostics` in `db`
   |
   = note: this error originates in the macro `tauri::generate_handler` (in Nightly builds, run with -Z macro-backtrace for more info)

error[E0433]: cannot find `__cmd__app_diagnostics` in `db`
  --> src\lib.rs:36:243
   |
36 | ...w, db::records_import_apply, db::app_diagnostics])
   |                                     ^^^^^^^^^^^^^^^ could not find `__cmd__app_diagnostics` in `db`

error[E0425]: cannot find value `TEST_COUNTER` in this scope
    --> src\db.rs:1128:108
     |
1128 | ...ightline_meta_{}_{}.db", std::process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                                 ^^^^^^^^^^^^ not found in this scope
     |
note: static `crate::db::tests::TEST_COUNTER` exists but is inaccessible
    --> src\db.rs:39:5
     |
  39 |     static TEST_COUNTER: AtomicU64 = AtomicU64::new(0);
     |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ not accessible

error[E0433]: cannot find type `Ordering` in this scope
    --> src\db.rs:1128:134
     |
1128 | ...:process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                              ^^^^^^^^ use of undeclared type `Ordering`
     |
help: consider importing one of these enums
     |
 514 +     use std::cmp::Ordering;
     |
 514 +     use std::sync::atomic::Ordering;
     |

error[E0425]: cannot find value `TEST_COUNTER` in this scope
    --> src\db.rs:1243:106
     |
1243 | ..."sightline_bk_{}_{}.db", std::process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                                 ^^^^^^^^^^^^ not found in this scope
     |
note: static `crate::db::tests::TEST_COUNTER` exists but is inaccessible
    --> src\db.rs:39:5
     |
  39 |     static TEST_COUNTER: AtomicU64 = AtomicU64::new(0);
     |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ not accessible

error[E0433]: cannot find type `Ordering` in this scope
    --> src\db.rs:1243:132
     |
1243 | ...:process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                              ^^^^^^^^ use of undeclared type `Ordering`
     |
help: consider importing one of these enums
     |
 514 +     use std::cmp::Ordering;
     |
 514 +     use std::sync::atomic::Ordering;
     |

For more information about this error, try `rustc --explain E0433`.
error: could not compile `sightline` (lib) due to 2 previous errors
warning: build failed, waiting for other jobs to finish...
Some errors have detailed explanations: E0425, E0428, E0433.
For more information about an error, try `rustc --explain E0425`.
error: could not compile `sightline` (lib test) due to 7 previous errors

```
- backend-tests: FAIL attempt 3
```
 &PathBuf) -> Result<Connection, String> {
  |        ----                    ^^^^^^^^^^^^^^^^^^^^^^^^^^ expected `Result<Connection, String>`, found `()`
  |        |
  |        implicitly returns `()` as its body has no tail or `return` expression
  |
  = note:   expected enum `Result<Connection, std::string::String>`
          found unit type `()`

error[E0425]: cannot find value `TEST_COUNTER` in this scope
    --> src\db.rs:1124:108
     |
1124 | ...ightline_meta_{}_{}.db", std::process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                                 ^^^^^^^^^^^^ not found in this scope

error[E0433]: cannot find type `Ordering` in this scope
    --> src\db.rs:1124:134
     |
1124 | ...:process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                              ^^^^^^^^ use of undeclared type `Ordering`
     |
help: consider importing one of these enums
     |
 510 +     use std::cmp::Ordering;
     |
 510 +     use std::sync::atomic::Ordering;
     |

error[E0425]: cannot find value `TEST_COUNTER` in this scope
    --> src\db.rs:1239:106
     |
1239 | ..."sightline_bk_{}_{}.db", std::process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                                 ^^^^^^^^^^^^ not found in this scope

error[E0433]: cannot find type `Ordering` in this scope
    --> src\db.rs:1239:132
     |
1239 | ...:process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                              ^^^^^^^^ use of undeclared type `Ordering`
     |
help: consider importing one of these enums
     |
 510 +     use std::cmp::Ordering;
     |
 510 +     use std::sync::atomic::Ordering;
     |

warning: cannot test inner items
  --> src\db.rs:46:5
   |
46 |     #[test]
   |     ^^^^^^^
   |
   = note: `#[warn(unnameable_test_items)]` on by default

warning: cannot test inner items
  --> src\db.rs:67:5
   |
67 |     #[test]
   |     ^^^^^^^

warning: cannot test inner items
  --> src\db.rs:93:5
   |
93 |     #[test]
   |     ^^^^^^^

error[E0308]: mismatched types
 --> src\db.rs:8:32
  |
8 | pub fn init(path: &PathBuf) -> Result<Connection, String> {
  |        ----                    ^^^^^^^^^^^^^^^^^^^^^^^^^^ expected `Result<Connection, String>`, found `()`
  |        |
  |        implicitly returns `()` as its body has no tail or `return` expression
  |
  = note:   expected enum `Result<rusqlite::Connection, std::string::String>`
          found unit type `()`

Some errors have detailed explanations: E0308, E0433.
For more information about an error, try `rustc --explain E0308`.
error: could not compile `sightline` (lib) due to 4 previous errors
warning: build failed, waiting for other jobs to finish...
Some errors have detailed explanations: E0308, E0425, E0428, E0433.
warning: `sightline` (lib test) generated 3 warnings
error: could not compile `sightline` (lib test) due to 9 previous errors; 3 warnings emitted

```
- backend-tests: PARKED after 3 attempts, continuing to next task
- cargo-test-proof: FAIL attempt 1
```
rs:1124:108
     |
1124 | ...ightline_meta_{}_{}.db", std::process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                                 ^^^^^^^^^^^^ not found in this scope

error[E0433]: cannot find type `Ordering` in this scope
    --> src\db.rs:1124:134
     |
1124 | ...:process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                              ^^^^^^^^ use of undeclared type `Ordering`
     |
help: consider importing one of these enums
     |
 510 +     use std::cmp::Ordering;
     |
 510 +     use std::sync::atomic::Ordering;
     |

error[E0425]: cannot find value `TEST_COUNTER` in this scope
    --> src\db.rs:1239:106
     |
1239 | ..."sightline_bk_{}_{}.db", std::process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                                 ^^^^^^^^^^^^ not found in this scope

error[E0433]: cannot find type `Ordering` in this scope
    --> src\db.rs:1239:132
     |
1239 | ...:process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                              ^^^^^^^^ use of undeclared type `Ordering`
     |
help: consider importing one of these enums
     |
 510 +     use std::cmp::Ordering;
     |
 510 +     use std::sync::atomic::Ordering;
     |

warning: cannot test inner items
  --> src\db.rs:46:5
   |
46 |     #[test]
   |     ^^^^^^^
   |
   = note: `#[warn(unnameable_test_items)]` on by default

warning: cannot test inner items
  --> src\db.rs:67:5
   |
67 |     #[test]
   |     ^^^^^^^

warning: cannot test inner items
  --> src\db.rs:93:5
   |
93 |     #[test]
   |     ^^^^^^^

error[E0308]: mismatched types
 --> src\db.rs:8:32
  |
8 | pub fn init(path: &PathBuf) -> Result<Connection, String> {
  |        ----                    ^^^^^^^^^^^^^^^^^^^^^^^^^^ expected `Result<Connection, String>`, found `()`
  |        |
  |        implicitly returns `()` as its body has no tail or `return` expression
  |
  = note:   expected enum `Result<Connection, std::string::String>`
          found unit type `()`

error[E0308]: mismatched types
 --> src\db.rs:8:32
  |
8 | pub fn init(path: &PathBuf) -> Result<Connection, String> {
  |        ----                    ^^^^^^^^^^^^^^^^^^^^^^^^^^ expected `Result<Connection, String>`, found `()`
  |        |
  |        implicitly returns `()` as its body has no tail or `return` expression
  |
  = note:   expected enum `Result<rusqlite::Connection, std::string::String>`
          found unit type `()`

Some errors have detailed explanations: E0308, E0433.
For more information about an error, try `rustc --explain E0308`.
error: could not compile `sightline` (lib) due to 4 previous errors
warning: build failed, waiting for other jobs to finish...
Some errors have detailed explanations: E0308, E0425, E0428, E0433.
warning: `sightline` (lib test) generated 3 warnings
error: could not compile `sightline` (lib test) due to 9 previous errors; 3 warnings emitted

```
- cargo-test-proof: FAIL attempt 2
```
rs:1124:108
     |
1124 | ...ightline_meta_{}_{}.db", std::process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                                 ^^^^^^^^^^^^ not found in this scope

error[E0433]: cannot find type `Ordering` in this scope
    --> src\db.rs:1124:134
     |
1124 | ...:process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                              ^^^^^^^^ use of undeclared type `Ordering`
     |
help: consider importing one of these enums
     |
 510 +     use std::cmp::Ordering;
     |
 510 +     use std::sync::atomic::Ordering;
     |

error[E0425]: cannot find value `TEST_COUNTER` in this scope
    --> src\db.rs:1239:106
     |
1239 | ..."sightline_bk_{}_{}.db", std::process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                                 ^^^^^^^^^^^^ not found in this scope

error[E0433]: cannot find type `Ordering` in this scope
    --> src\db.rs:1239:132
     |
1239 | ...:process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                              ^^^^^^^^ use of undeclared type `Ordering`
     |
help: consider importing one of these enums
     |
 510 +     use std::cmp::Ordering;
     |
 510 +     use std::sync::atomic::Ordering;
     |

warning: cannot test inner items
  --> src\db.rs:46:5
   |
46 |     #[test]
   |     ^^^^^^^
   |
   = note: `#[warn(unnameable_test_items)]` on by default

warning: cannot test inner items
  --> src\db.rs:67:5
   |
67 |     #[test]
   |     ^^^^^^^

warning: cannot test inner items
  --> src\db.rs:93:5
   |
93 |     #[test]
   |     ^^^^^^^

error[E0308]: mismatched types
 --> src\db.rs:8:32
  |
8 | pub fn init(path: &PathBuf) -> Result<Connection, String> {
  |        ----                    ^^^^^^^^^^^^^^^^^^^^^^^^^^ expected `Result<Connection, String>`, found `()`
  |        |
  |        implicitly returns `()` as its body has no tail or `return` expression
  |
  = note:   expected enum `Result<Connection, std::string::String>`
          found unit type `()`

error[E0308]: mismatched types
 --> src\db.rs:8:32
  |
8 | pub fn init(path: &PathBuf) -> Result<Connection, String> {
  |        ----                    ^^^^^^^^^^^^^^^^^^^^^^^^^^ expected `Result<Connection, String>`, found `()`
  |        |
  |        implicitly returns `()` as its body has no tail or `return` expression
  |
  = note:   expected enum `Result<rusqlite::Connection, std::string::String>`
          found unit type `()`

Some errors have detailed explanations: E0308, E0433.
For more information about an error, try `rustc --explain E0308`.
error: could not compile `sightline` (lib) due to 4 previous errors
warning: build failed, waiting for other jobs to finish...
Some errors have detailed explanations: E0308, E0425, E0428, E0433.
warning: `sightline` (lib test) generated 3 warnings
error: could not compile `sightline` (lib test) due to 9 previous errors; 3 warnings emitted

```
- cargo-test-proof: FAIL attempt 3
```
rs:1124:108
     |
1124 | ...ightline_meta_{}_{}.db", std::process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                                 ^^^^^^^^^^^^ not found in this scope

error[E0433]: cannot find type `Ordering` in this scope
    --> src\db.rs:1124:134
     |
1124 | ...:process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                              ^^^^^^^^ use of undeclared type `Ordering`
     |
help: consider importing one of these enums
     |
 510 +     use std::cmp::Ordering;
     |
 510 +     use std::sync::atomic::Ordering;
     |

error[E0425]: cannot find value `TEST_COUNTER` in this scope
    --> src\db.rs:1239:106
     |
1239 | ..."sightline_bk_{}_{}.db", std::process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                                 ^^^^^^^^^^^^ not found in this scope

error[E0433]: cannot find type `Ordering` in this scope
    --> src\db.rs:1239:132
     |
1239 | ...:process::id(), TEST_COUNTER.fetch_add(1, Ordering::SeqCst)));
     |                                              ^^^^^^^^ use of undeclared type `Ordering`
     |
help: consider importing one of these enums
     |
 510 +     use std::cmp::Ordering;
     |
 510 +     use std::sync::atomic::Ordering;
     |

warning: cannot test inner items
  --> src\db.rs:46:5
   |
46 |     #[test]
   |     ^^^^^^^
   |
   = note: `#[warn(unnameable_test_items)]` on by default

warning: cannot test inner items
  --> src\db.rs:67:5
   |
67 |     #[test]
   |     ^^^^^^^

warning: cannot test inner items
  --> src\db.rs:93:5
   |
93 |     #[test]
   |     ^^^^^^^

error[E0308]: mismatched types
 --> src\db.rs:8:32
  |
8 | pub fn init(path: &PathBuf) -> Result<Connection, String> {
  |        ----                    ^^^^^^^^^^^^^^^^^^^^^^^^^^ expected `Result<Connection, String>`, found `()`
  |        |
  |        implicitly returns `()` as its body has no tail or `return` expression
  |
  = note:   expected enum `Result<Connection, std::string::String>`
          found unit type `()`

error[E0308]: mismatched types
 --> src\db.rs:8:32
  |
8 | pub fn init(path: &PathBuf) -> Result<Connection, String> {
  |        ----                    ^^^^^^^^^^^^^^^^^^^^^^^^^^ expected `Result<Connection, String>`, found `()`
  |        |
  |        implicitly returns `()` as its body has no tail or `return` expression
  |
  = note:   expected enum `Result<rusqlite::Connection, std::string::String>`
          found unit type `()`

Some errors have detailed explanations: E0308, E0433.
For more information about an error, try `rustc --explain E0308`.
error: could not compile `sightline` (lib) due to 4 previous errors
warning: build failed, waiting for other jobs to finish...
Some errors have detailed explanations: E0308, E0425, E0428, E0433.
warning: `sightline` (lib test) generated 3 warnings
error: could not compile `sightline` (lib test) due to 9 previous errors; 3 warnings emitted

```
- cargo-test-proof: PARKED after 3 attempts, continuing to next task
- frontend-import-ui: SKIP already PASS 2026-12-27T14:50:12
- feature-status: SKIP already PASS 2026-12-27T14:50:40

===== DECISION-NEEDED.md =====
Parked tasks (evidence above): backend-tests, cargo-check, cargo-test-proof

===== ORCHESTRATOR LOG TAIL =====
2026-12-27T14:57:38 RUN backend-tests attempt 2
2026-12-27T14:58:02 VERDICT backend-tests FAIL attempt 2
2026-12-27T14:58:02 RUN backend-tests attempt 3
2026-12-27T14:58:19 VERDICT backend-tests FAIL attempt 3
2026-12-27T14:58:19 RUN cargo-test-proof attempt 1
2026-12-27T14:58:21 VERDICT cargo-test-proof FAIL attempt 1
2026-12-27T14:58:21 RUN cargo-test-proof attempt 2
2026-12-27T14:58:22 VERDICT cargo-test-proof FAIL attempt 2
2026-12-27T14:58:22 RUN cargo-test-proof attempt 3
2026-12-27T14:58:23 VERDICT cargo-test-proof FAIL attempt 3
2026-12-27T14:58:25 BRIDGE evidence push 0 To https://github.com/michael3043-cpu/sightline-bridge.git
   776a46a..f1500d1  main -> main
2026-12-27T14:58:25 idle, polling in 120 s
2026-12-27T15:00:26 BRIDGE pull 0 Already up to date.
2026-12-27T15:00:26 RUN cargo-check attempt 1
2026-12-27T15:00:27 VERDICT cargo-check FAIL attempt 1
2026-12-27T15:00:27 RUN cargo-check attempt 2
2026-12-27T15:00:27 VERDICT cargo-check FAIL attempt 2
2026-12-27T15:00:27 RUN cargo-check attempt 3
2026-12-27T15:00:28 VERDICT cargo-check FAIL attempt 3
2026-12-27T15:00:28 RUN backend-tests attempt 1
2026-12-27T15:00:58 VERDICT backend-tests FAIL attempt 1
2026-12-27T15:00:58 RUN backend-tests attempt 2
2026-12-27T15:01:18 VERDICT backend-tests FAIL attempt 2
2026-12-27T15:01:18 RUN backend-tests attempt 3
2026-12-27T15:01:46 VERDICT backend-tests FAIL attempt 3
2026-12-27T15:01:46 RUN cargo-test-proof attempt 1
2026-12-27T15:01:47 VERDICT cargo-test-proof FAIL attempt 1
2026-12-27T15:01:47 RUN cargo-test-proof attempt 2
2026-12-27T15:01:48 VERDICT cargo-test-proof FAIL attempt 2
2026-12-27T15:01:48 RUN cargo-test-proof attempt 3
2026-12-27T15:01:49 VERDICT cargo-test-proof FAIL attempt 3
2026-12-27T15:01:52 BRIDGE evidence push 0 To https://github.com/michael3043-cpu/sightline-bridge.git
   f1500d1..2b3fc65  main -> main
2026-12-27T15:01:52 idle, polling in 120 s
2026-12-27T15:03:52 BRIDGE pull 0 Already up to date.
2026-12-27T15:03:52 RUN cargo-check attempt 1
2026-12-27T15:03:53 VERDICT cargo-check FAIL attempt 1
2026-12-27T15:03:53 RUN cargo-check attempt 2
2026-12-27T15:03:54 VERDICT cargo-check FAIL attempt 2
2026-12-27T15:03:54 RUN cargo-check attempt 3
2026-12-27T15:03:55 VERDICT cargo-check FAIL attempt 3
2026-12-27T15:03:55 RUN backend-tests attempt 1
2026-12-27T15:04:10 VERDICT backend-tests FAIL attempt 1
2026-12-27T15:04:10 RUN backend-tests attempt 2
2026-12-27T15:04:52 VERDICT backend-tests FAIL attempt 2
2026-12-27T15:04:52 RUN backend-tests attempt 3
2026-12-27T15:05:12 VERDICT backend-tests FAIL attempt 3
2026-12-27T15:05:12 RUN cargo-test-proof attempt 1
2026-12-27T15:05:13 VERDICT cargo-test-proof FAIL attempt 1
2026-12-27T15:05:13 RUN cargo-test-proof attempt 2
2026-12-27T15:05:15 VERDICT cargo-test-proof FAIL attempt 2
2026-12-27T15:05:15 RUN cargo-test-proof attempt 3
2026-12-27T15:05:16 VERDICT cargo-test-proof FAIL attempt 3
2026-12-27T15:05:18 BRIDGE evidence push 0 To https://github.com/michael3043-cpu/sightline-bridge.git
   2b3fc65..e30b1ac  main -> main
2026-12-27T15:05:18 idle, polling in 120 s
2026-12-27T15:07:18 BRIDGE pull 0 Already up to date.
2026-12-27T15:07:18 RUN cargo-check attempt 1
2026-12-27T15:07:19 VERDICT cargo-check FAIL attempt 1
2026-12-27T15:07:19 RUN cargo-check attempt 2
2026-12-27T15:07:20 VERDICT cargo-check FAIL attempt 2
2026-12-27T15:07:20 RUN cargo-check attempt 3
2026-12-27T15:07:21 VERDICT cargo-check FAIL attempt 3
2026-12-27T15:07:21 RUN backend-tests attempt 1
2026-12-27T15:07:46 VERDICT backend-tests FAIL attempt 1
2026-12-27T15:07:46 RUN backend-tests attempt 2
2026-12-27T15:08:23 VERDICT backend-tests FAIL attempt 2
2026-12-27T15:08:23 RUN backend-tests attempt 3
2026-12-27T15:10:08 VERDICT backend-tests FAIL attempt 3
2026-12-27T15:10:08 RUN cargo-test-proof attempt 1
2026-12-27T15:10:09 VERDICT cargo-test-proof FAIL attempt 1
2026-12-27T15:10:09 RUN cargo-test-proof attempt 2
2026-12-27T15:10:10 VERDICT cargo-test-proof FAIL attempt 2
2026-12-27T15:10:10 RUN cargo-test-proof attempt 3
2026-12-27T15:10:12 VERDICT cargo-test-proof FAIL attempt 3
2026-12-27T15:10:13 BRIDGE evidence push 0 To https://github.com/michael3043-cpu/sightline-bridge.git
   e30b1ac..ae9f143  main -> main
2026-12-27T15:10:13 idle, polling in 120 s
2026-12-27T15:12:14 BRIDGE pull 0 Already up to date.
2026-12-27T15:12:14 RUN cargo-check attempt 1
2026-12-27T15:12:15 VERDICT cargo-check FAIL attempt 1
2026-12-27T15:12:15 RUN cargo-check attempt 2
2026-12-27T15:12:16 VERDICT cargo-check FAIL attempt 2
2026-12-27T15:12:16 RUN cargo-check attempt 3
2026-12-27T15:12:17 VERDICT cargo-check FAIL attempt 3
2026-12-27T15:12:17 RUN backend-tests attempt 1
2026-12-27T15:12:52 VERDICT backend-tests FAIL attempt 1
2026-12-27T15:12:52 RUN backend-tests attempt 2
2026-12-27T15:14:24 VERDICT backend-tests FAIL attempt 2
2026-12-27T15:14:24 RUN backend-tests attempt 3
2026-12-27T15:15:42 VERDICT backend-tests FAIL attempt 3
2026-12-27T15:15:42 RUN cargo-test-proof attempt 1
2026-12-27T15:15:44 VERDICT cargo-test-proof FAIL attempt 1
2026-12-27T15:15:44 RUN cargo-test-proof attempt 2
2026-12-27T15:15:45 VERDICT cargo-test-proof FAIL attempt 2
2026-12-27T15:15:45 RUN cargo-test-proof attempt 3
2026-12-27T15:15:46 VERDICT cargo-test-proof FAIL attempt 3
2026-12-27T15:15:49 BRIDGE evidence push 0 To https://github.com/michael3043-cpu/sightline-bridge.git
   ae9f143..b71e353  main -> main
2026-12-27T15:15:49 idle, polling in 120 s
2026-12-27T15:17:49 BRIDGE pull 0 Already up to date.
2026-12-27T15:17:49 RUN cargo-check attempt 1
2026-12-27T15:17:52 VERDICT cargo-check FAIL attempt 1
2026-12-27T15:17:52 RUN cargo-check attempt 2
2026-12-27T15:17:52 VERDICT cargo-check FAIL attempt 2
2026-12-27T15:17:52 RUN cargo-check attempt 3
2026-12-27T15:17:53 VERDICT cargo-check FAIL attempt 3
2026-12-27T15:17:53 RUN backend-tests attempt 1
2026-12-27T15:18:11 VERDICT backend-tests FAIL attempt 1
2026-12-27T15:18:11 RUN backend-tests attempt 2
2026-12-27T15:18:43 VERDICT backend-tests FAIL attempt 2
2026-12-27T15:18:43 RUN backend-tests attempt 3
2026-12-27T15:19:19 VERDICT backend-tests FAIL attempt 3
2026-12-27T15:19:19 RUN cargo-test-proof attempt 1
2026-12-27T15:19:20 VERDICT cargo-test-proof FAIL attempt 1
2026-12-27T15:19:20 RUN cargo-test-proof attempt 2
2026-12-27T15:19:22 VERDICT cargo-test-proof FAIL attempt 2
2026-12-27T15:19:22 RUN cargo-test-proof attempt 3
2026-12-27T15:19:23 VERDICT cargo-test-proof FAIL attempt 3