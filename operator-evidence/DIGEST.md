@michael3043-cpu SIGHTLINE BRIDGE EVIDENCE DIGEST 2026-12-27T14:54:15

===== STATUS.json =====
{
  "operator": "v61",
  "ts": "2026-12-27T14:54:15",
  "cycle": 2,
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
    "cargo-check": 6,
    "backend-tests": 6,
    "cargo-test-proof": 6,
    "frontend-import-ui": 1,
    "feature-status": 1
  },
  "packs_done": []
}

===== PHASE-REPORT.md =====
# Sightline v61 cycle 2 2026-12-27T14:52:43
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
[{"step": "replace_exact", "file": "src-tauri/src/db.rs", "ok": true, "detail": "replaced exactly once"}]
verify exit=101
stdout:

stderr:
   Compiling sightline v0.20.3 (C:\Users\micha\Documents\GitHub\sightline\src-tauri)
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

error[E0277]: the trait bound `serde_json::Value: ToSql` is not satisfied
   --> src\db.rs:761:17
    |
761 |                 rusqlite::params![key, rec_id],
    |                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^ the trait `ToSql` is not implemented for `serde_json::Value`
    |
    = help: the following other types implement trait `ToSql`:
              &T
              Arc<T>
              Box<T>
              Cow<'_, T>
              NonZero<i16>
              NonZero<i32>
              NonZero<i64>
              NonZero<i8>
            and 29 others
    = note: required for `&serde_json::Value` to implement `ToSql`
    = note: required for the cast from `&&serde_json::Value` to `&dyn ToSql`
    = note: this error originates in the macro `rusqlite::params` (in Nightly builds, run with -Z macro-backtrace for more info)

error[E0658]: use of unstable library feature `str_as_str`
  --> src\feeder.rs:39:42
   |
39 |             assert!(obj.contains_key(key.as_str()), "missing expected key: {}", key);
   |                                          ^^^^^^
   |
   = note: see issue #130366 <https://github.com/rust-lang/rust/issues/130366> for more information

For more information about this error, try `rustc --explain E0433`.
error: could not compile `sightline` (lib) due to 2 previous errors
warning: build failed, waiting for other jobs to finish...
Some errors have detailed explanations: E0277, E0433, E0658.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `sightline` (lib test) due to 4 previous errors

```
- backend-tests: FAIL attempt 2
```
[{"step": "replace_exact", "file": "src-tauri/src/db.rs", "ok": true, "detail": "replaced exactly once"}, {"step": "replace_exact", "file": "src-tauri/src/feeder.rs", "ok": true, "detail": "replaced exactly once"}]
verify exit=101
stdout:

stderr:
   Compiling sightline v0.20.3 (C:\Users\micha\Documents\GitHub\sightline\src-tauri)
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

error[E0277]: the trait bound `std::string::String: Borrow<&str>` is not satisfied
  --> src\feeder.rs:39:38
   |
39 |             assert!(obj.contains_key(key), "missing expected key: {}", key);
   |                         ------------ ^^^ the trait `Borrow<&str>` is not implemented for `std::string::String`
   |                         |
   |                         required by a bound introduced by this call
   |
help: the trait `Borrow<&_>` is not implemented for `std::string::String`
      but trait `Borrow<_>` is implemented for it
  --> /rustc/4fe83d837d4fb63f0c49e9bf5c74ea07cb8ced25/library/alloc\src\str.rs:239:0
   = help: for that trait implementation, expected `str`, found `&str`
note: required by a bound in `serde_json::Map::<std::string::String, serde_json::Value>::contains_key`
  --> C:\Users\micha\.cargo\registry\src\index.crates.io-1949cf8c6b5b557f\serde_json-1.0.157\src\map.rs:98:17
   |
48 | impl Map<String, Value> {
...
96 |     pub fn contains_key<Q>(&self, key: &Q) -> bool
97 |     where
98 |         String: Borrow<Q>,
   |                 ^^^^^^^^^ required by this bound in `Map::<String, Value>::contains_key`

For more information about this error, try `rustc --explain E0433`.
error: could not compile `sightline` (lib) due to 2 previous errors
warning: build failed, waiting for other jobs to finish...
Some errors have detailed explanations: E0277, E0433.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `sightline` (lib test) due to 3 previous errors

```
- backend-tests: FAIL attempt 3
```
[{"step": "replace_exact", "file": "src-tauri/src/feeder.rs", "ok": false, "detail": "find matched 0 times, need exactly 1"}]
verify exit=101
stdout:

stderr:
   Compiling sightline v0.20.3 (C:\Users\micha\Documents\GitHub\sightline\src-tauri)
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

error[E0277]: the trait bound `std::string::String: Borrow<&str>` is not satisfied
  --> src\feeder.rs:39:38
   |
39 |             assert!(obj.contains_key(key), "missing expected key: {}", key);
   |                         ------------ ^^^ the trait `Borrow<&str>` is not implemented for `std::string::String`
   |                         |
   |                         required by a bound introduced by this call
   |
help: the trait `Borrow<&_>` is not implemented for `std::string::String`
      but trait `Borrow<_>` is implemented for it
  --> /rustc/4fe83d837d4fb63f0c49e9bf5c74ea07cb8ced25/library/alloc\src\str.rs:239:0
   = help: for that trait implementation, expected `str`, found `&str`
note: required by a bound in `serde_json::Map::<std::string::String, serde_json::Value>::contains_key`
  --> C:\Users\micha\.cargo\registry\src\index.crates.io-1949cf8c6b5b557f\serde_json-1.0.157\src\map.rs:98:17
   |
48 | impl Map<String, Value> {
...
96 |     pub fn contains_key<Q>(&self, key: &Q) -> bool
97 |     where
98 |         String: Borrow<Q>,
   |                 ^^^^^^^^^ required by this bound in `Map::<String, Value>::contains_key`

For more information about this error, try `rustc --explain E0433`.
error: could not compile `sightline` (lib) due to 2 previous errors
warning: build failed, waiting for other jobs to finish...
Some errors have detailed explanations: E0277, E0433.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `sightline` (lib test) due to 3 previous errors

```
- backend-tests: PARKED after 3 attempts, continuing to next task
- cargo-test-proof: FAIL attempt 1
```
exit=101
stdout:

stderr:
   Compiling sightline v0.20.3 (C:\Users\micha\Documents\GitHub\sightline\src-tauri)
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

error[E0277]: the trait bound `std::string::String: Borrow<&str>` is not satisfied
  --> src\feeder.rs:39:38
   |
39 |             assert!(obj.contains_key(key), "missing expected key: {}", key);
   |                         ------------ ^^^ the trait `Borrow<&str>` is not implemented for `std::string::String`
   |                         |
   |                         required by a bound introduced by this call
   |
help: the trait `Borrow<&_>` is not implemented for `std::string::String`
      but trait `Borrow<_>` is implemented for it
  --> /rustc/4fe83d837d4fb63f0c49e9bf5c74ea07cb8ced25/library/alloc\src\str.rs:239:0
   = help: for that trait implementation, expected `str`, found `&str`
note: required by a bound in `serde_json::Map::<std::string::String, serde_json::Value>::contains_key`
  --> C:\Users\micha\.cargo\registry\src\index.crates.io-1949cf8c6b5b557f\serde_json-1.0.157\src\map.rs:98:17
   |
48 | impl Map<String, Value> {
...
96 |     pub fn contains_key<Q>(&self, key: &Q) -> bool
97 |     where
98 |         String: Borrow<Q>,
   |                 ^^^^^^^^^ required by this bound in `Map::<String, Value>::contains_key`

For more information about this error, try `rustc --explain E0433`.
error: could not compile `sightline` (lib) due to 2 previous errors
warning: build failed, waiting for other jobs to finish...
Some errors have detailed explanations: E0277, E0433.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `sightline` (lib test) due to 3 previous errors

```
- cargo-test-proof: FAIL attempt 2
```
exit=101
stdout:

stderr:
   Compiling sightline v0.20.3 (C:\Users\micha\Documents\GitHub\sightline\src-tauri)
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

error[E0277]: the trait bound `std::string::String: Borrow<&str>` is not satisfied
  --> src\feeder.rs:39:38
   |
39 |             assert!(obj.contains_key(key), "missing expected key: {}", key);
   |                         ------------ ^^^ the trait `Borrow<&str>` is not implemented for `std::string::String`
   |                         |
   |                         required by a bound introduced by this call
   |
help: the trait `Borrow<&_>` is not implemented for `std::string::String`
      but trait `Borrow<_>` is implemented for it
  --> /rustc/4fe83d837d4fb63f0c49e9bf5c74ea07cb8ced25/library/alloc\src\str.rs:239:0
   = help: for that trait implementation, expected `str`, found `&str`
note: required by a bound in `serde_json::Map::<std::string::String, serde_json::Value>::contains_key`
  --> C:\Users\micha\.cargo\registry\src\index.crates.io-1949cf8c6b5b557f\serde_json-1.0.157\src\map.rs:98:17
   |
48 | impl Map<String, Value> {
...
96 |     pub fn contains_key<Q>(&self, key: &Q) -> bool
97 |     where
98 |         String: Borrow<Q>,
   |                 ^^^^^^^^^ required by this bound in `Map::<String, Value>::contains_key`

For more information about this error, try `rustc --explain E0433`.
error: could not compile `sightline` (lib) due to 2 previous errors
warning: build failed, waiting for other jobs to finish...
Some errors have detailed explanations: E0277, E0433.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `sightline` (lib test) due to 3 previous errors

```
- cargo-test-proof: FAIL attempt 3
```
exit=101
stdout:

stderr:
   Compiling sightline v0.20.3 (C:\Users\micha\Documents\GitHub\sightline\src-tauri)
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

error[E0277]: the trait bound `std::string::String: Borrow<&str>` is not satisfied
  --> src\feeder.rs:39:38
   |
39 |             assert!(obj.contains_key(key), "missing expected key: {}", key);
   |                         ------------ ^^^ the trait `Borrow<&str>` is not implemented for `std::string::String`
   |                         |
   |                         required by a bound introduced by this call
   |
help: the trait `Borrow<&_>` is not implemented for `std::string::String`
      but trait `Borrow<_>` is implemented for it
  --> /rustc/4fe83d837d4fb63f0c49e9bf5c74ea07cb8ced25/library/alloc\src\str.rs:239:0
   = help: for that trait implementation, expected `str`, found `&str`
note: required by a bound in `serde_json::Map::<std::string::String, serde_json::Value>::contains_key`
  --> C:\Users\micha\.cargo\registry\src\index.crates.io-1949cf8c6b5b557f\serde_json-1.0.157\src\map.rs:98:17
   |
48 | impl Map<String, Value> {
...
96 |     pub fn contains_key<Q>(&self, key: &Q) -> bool
97 |     where
98 |         String: Borrow<Q>,
   |                 ^^^^^^^^^ required by this bound in `Map::<String, Value>::contains_key`

For more information about this error, try `rustc --explain E0433`.
error: could not compile `sightline` (lib) due to 2 previous errors
warning: build failed, waiting for other jobs to finish...
Some errors have detailed explanations: E0277, E0433.
For more information about an error, try `rustc --explain E0277`.
error: could not compile `sightline` (lib test) due to 3 previous errors

```
- cargo-test-proof: PARKED after 3 attempts, continuing to next task
- frontend-import-ui: SKIP already PASS 2026-12-27T14:50:12
- feature-status: SKIP already PASS 2026-12-27T14:50:40

===== DECISION-NEEDED.md =====
Parked tasks (evidence above): backend-tests, cargo-check, cargo-test-proof

===== ORCHESTRATOR LOG TAIL =====
2026-12-27T14:31:16 BRIDGE idle, polling GitHub again in 120s
2026-12-27T14:33:16 BRIDGE sync in-sync
2026-12-27T14:33:16 BRIDGE evidence digest throttled (<10m, queued)
2026-12-27T14:33:16 FAILURE MEMORY: lead generation parked, same task failed twice: {'lead-cargo-check': 2} awaiting XO pack/update
2026-12-27T14:33:16 BRIDGE idle, polling GitHub again in 120s
2026-12-27T14:35:17 BRIDGE sync in-sync
2026-12-27T14:35:17 BRIDGE evidence digest throttled (<10m, queued)
2026-12-27T14:35:17 FAILURE MEMORY: lead generation parked, same task failed twice: {'lead-cargo-check': 2} awaiting XO pack/update
2026-12-27T14:35:17 BRIDGE idle, polling GitHub again in 120s
2026-12-27T14:37:17 BRIDGE sync in-sync
2026-12-27T14:37:17 BRIDGE evidence digest throttled (<10m, queued)
2026-12-27T14:37:17 FAILURE MEMORY: lead generation parked, same task failed twice: {'lead-cargo-check': 2} awaiting XO pack/update
2026-12-27T14:37:17 BRIDGE idle, polling GitHub again in 120s
2026-12-27T14:39:18 BRIDGE sync in-sync
2026-12-27T14:39:18 BRIDGE evidence digest throttled (<10m, queued)
2026-12-27T14:39:18 FAILURE MEMORY: lead generation parked, same task failed twice: {'lead-cargo-check': 2} awaiting XO pack/update
2026-12-27T14:39:18 BRIDGE idle, polling GitHub again in 120s
2026-12-27T14:41:18 BRIDGE sync in-sync
2026-12-27T14:41:18 BRIDGE digest written for bot workflow issue
2026-12-27T14:41:18 BRIDGE evidence digest written (bot workflow will issue+assign)
2026-12-27T14:41:19 BRIDGE sync in-sync
2026-12-27T14:41:21 BRIDGE push ok branch 'main' set up to track 'origin/main'.
To https://github.com/michael3043-cpu/sightline-bridge.git
   aa931df..8e7dab8  HEAD -> main | evidence deduped
2026-12-27T14:41:21 FAILURE MEMORY: lead generation parked, same task failed twice: {'lead-cargo-check': 2} awaiting XO pack/update
2026-12-27T14:41:21 BRIDGE idle, polling GitHub again in 120s
2026-12-27T14:43:21 BRIDGE sync in-sync
2026-12-27T14:43:21 BRIDGE evidence digest throttled (<10m, queued)
2026-12-27T14:43:21 FAILURE MEMORY: lead generation parked, same task failed twice: {'lead-cargo-check': 2} awaiting XO pack/update
2026-12-27T14:43:21 BRIDGE idle, polling GitHub again in 120s
2026-12-27T14:45:22 BRIDGE sync in-sync
2026-12-27T14:45:22 BRIDGE evidence digest throttled (<10m, queued)
2026-12-27T14:45:22 FAILURE MEMORY: lead generation parked, same task failed twice: {'lead-cargo-check': 2} awaiting XO pack/update
2026-12-27T14:45:22 BRIDGE idle, polling GitHub again in 120s
2026-12-27T14:47:22 BRIDGE sync ff 8..a60981f
Fast-forward
 operator-update/orchestrator.py | 1258 +++++++++------------------------------
 operator-update/pending.json    |    6 +-
 2 files changed, 288 insertions(+), 976 deletions(-)
2026-12-27T14:47:22 PACKAGING RULE: capitalised duplicate ignored: Orchestrator.py
2026-12-27T14:47:22 PACKAGING RULE: capitalised duplicate ignored: Pending.json
2026-12-27T14:47:22 BRIDGE update fetched from repo, version v60
2026-12-27T14:47:23 BRIDGE self-update applied v60 backup C:\Sightline-Staff\bridge\backup-selfupdate-20261227-144722
2026-12-27T14:47:23 BRIDGE evidence published to repo operator-evidence 20261227-144723
2026-12-27T14:47:23 BRIDGE sync in-sync
2026-12-27T14:47:25 BRIDGE push ok branch 'main' set up to track 'origin/main'.
To https://github.com/michael3043-cpu/sightline-bridge.git
   a60981f..4c6d555  HEAD -> main | evidence digest throttled (<10m, queued)
2026-12-27T14:47:25 BRIDGE restarting into updated operator
2026-12-27T14:47:25 SIGHTLINE OPERATOR v60 RUNNING root= C:\Sightline-Staff\bridge repo= C:\Users\micha\Documents\GitHub\sightline
2026-12-27T14:47:26 BRIDGE pull 0 Already up to date.
2026-12-27T14:47:26 RUN feeder-restore attempt 1
2026-12-27T14:47:26 VERDICT feeder-restore PASS attempt 1
2026-12-27T14:47:26 PRODUCT commit branch '20b-truth' 1 ce-iter8.json
	bridge-evidence-m1-scan.json
	docs/
	evidence/
	m1-exit-criteria-pack.json
	src-tauri/tests/
	updater-gate-report.json

no changes added to commit (use "git add" and/or "git commit -a")
2026-12-27T14:47:26 RUN cargo-check attempt 1
2026-12-27T14:47:34 VERDICT cargo-check FAIL attempt 1
2026-12-27T14:47:34 RUN cargo-check attempt 2
2026-12-27T14:47:35 VERDICT cargo-check FAIL attempt 2
2026-12-27T14:47:35 RUN cargo-check attempt 3
2026-12-27T14:47:36 VERDICT cargo-check FAIL attempt 3
2026-12-27T14:47:36 RUN backend-tests attempt 1
2026-12-27T14:48:38 VERDICT backend-tests FAIL attempt 1
2026-12-27T14:48:38 RUN backend-tests attempt 2
2026-12-27T14:49:09 VERDICT backend-tests FAIL attempt 2
2026-12-27T14:49:09 RUN backend-tests attempt 3
2026-12-27T14:49:52 VERDICT backend-tests FAIL attempt 3
2026-12-27T14:49:52 RUN cargo-test-proof attempt 1
2026-12-27T14:49:54 VERDICT cargo-test-proof FAIL attempt 1
2026-12-27T14:49:54 RUN cargo-test-proof attempt 2
2026-12-27T14:49:55 VERDICT cargo-test-proof FAIL attempt 2
2026-12-27T14:49:55 RUN cargo-test-proof attempt 3
2026-12-27T14:49:56 VERDICT cargo-test-proof FAIL attempt 3
2026-12-27T14:49:56 RUN frontend-import-ui attempt 1
2026-12-27T14:50:12 VERDICT frontend-import-ui PASS attempt 1
2026-12-27T14:50:12 PRODUCT commit branch '20b-truth' 0 [20b-truth e6b93b2] bridge v60: frontend-import-ui
 4 files changed, 189 insertions(+), 60 deletions(-)
 create mode 100644 FRONTEND-IMPORT-CHECK.md
2026-12-27T14:50:14 PRODUCT push 0 To https://github.com/michael3043-cpu/sightline.git
   f5a6463..e6b93b2  20b-truth -> 20b-truth
2026-12-27T14:50:14 RUN feature-status attempt 1
2026-12-27T14:50:40 VERDICT feature-status PASS attempt 1
2026-12-27T14:50:40 PRODUCT commit branch '20b-truth' 0 [20b-truth 93243c1] bridge v60: feature-status
 1 file changed, 37 insertions(+), 24 deletions(-)
2026-12-27T14:50:41 PRODUCT push 0 To https://github.com/michael3043-cpu/sightline.git
   e6b93b2..93243c1  20b-truth -> 20b-truth
2026-12-27T14:50:42 BRIDGE evidence push 1 sitory pushing to
hint: the same ref. If you want to integrate the remote changes, use
hint: 'git pull' before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
2026-12-27T14:50:42 idle, polling in 120 s
2026-12-27T14:52:42 BRIDGE pull 0 Already up to date.
2026-12-27T14:52:42 UPDATE applied v60 -> v61 previous saved as orchestrator.prev.py, restarting
2026-12-27T14:52:42 SIGHTLINE OPERATOR v61 RUNNING root= C:\Sightline-Staff\bridge repo= C:\Users\micha\Documents\GitHub\sightline
2026-12-27T14:52:43 BRIDGE pull 0 Already up to date.
2026-12-27T14:52:43 RUN cargo-check attempt 1
2026-12-27T14:52:44 VERDICT cargo-check FAIL attempt 1
2026-12-27T14:52:44 RUN cargo-check attempt 2
2026-12-27T14:52:45 VERDICT cargo-check FAIL attempt 2
2026-12-27T14:52:45 RUN cargo-check attempt 3
2026-12-27T14:52:46 VERDICT cargo-check FAIL attempt 3
2026-12-27T14:52:46 RUN backend-tests attempt 1
2026-12-27T14:53:09 VERDICT backend-tests FAIL attempt 1
2026-12-27T14:53:09 RUN backend-tests attempt 2
2026-12-27T14:53:25 VERDICT backend-tests FAIL attempt 2
2026-12-27T14:53:25 RUN backend-tests attempt 3
2026-12-27T14:54:11 VERDICT backend-tests FAIL attempt 3
2026-12-27T14:54:11 RUN cargo-test-proof attempt 1
2026-12-27T14:54:12 VERDICT cargo-test-proof FAIL attempt 1
2026-12-27T14:54:12 RUN cargo-test-proof attempt 2
2026-12-27T14:54:14 VERDICT cargo-test-proof FAIL attempt 2
2026-12-27T14:54:14 RUN cargo-test-proof attempt 3
2026-12-27T14:54:15 VERDICT cargo-test-proof FAIL attempt 3