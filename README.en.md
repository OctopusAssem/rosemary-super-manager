# Super Manager — ReSukiSU v4.2.0-rc3 for rosemary (driver 35184)

> النسخة العربية: [README.md](README.md)

A "Super" ReSukiSU manager built from the **Baka-SU/BakaSU @ `fa8311f6` (v4.2.0-rc3)** source tree — the exact tree of kernel driver **35184** running on the Redmi Note 10S (rosemary) v9c kernel (BakaSU + SUSFS v2.3.0, NON-GKI 4.14).

## Why this manager?

The old manager (3.2.2-10-legacy) works with the kernel, but its ABI is older than the kernel driver and produces two errors:

| Error | Cause | Fixed here |
|---|---|---|
| `KernelSU: Unsupported profile version: 3` | The old manager sends the v3 `app_profile` struct; the kernel accepts v4 (776 bytes pre-v4) | This manager speaks **v4** and auto-migrates old v2/v3 profiles via `migrate_allowlist_profile` |
| `Error: Unknown feature: 4` | The old ksud only maps IDs 0..3 | `feature.rs` here supports all five features including `SelinuxHide = 4` (get/set/list/save/load/init) |

## What it ships (zero source patches)

Everything below is native to the `fa8311f6` tree:

- **Five-feature dashboard** in Settings: `su_compat`, `kernel_umount`, `sulog`, `adb_root`, `selinux_hide` — live kernel state (supported/managed), persisted to `/data/adb/ksu/.feature_config`, restored on boot.
- **SUSFS v2.3.0 management (sys_reboot ABI)**: full UI for sus_path / sus_map / open_redirect / spoof_cmdline / sus_kstat / spoof_uname / status — unsupported features self-disable based on kernel support (no v2.4+ calls such as `set_sus_path_uid_filter` on a 2.3.0 kernel). 100% compatible with `/data/adb/susfs4ksu/` scripts.
- **Bundled ksud**: `lib/arm64-v8a/libksud.so`, installed to `/data/adb/ksu/bin/ksud` by the manager automatically.
- **Built-in WebUI** (`WebUIActivity` + `WebViewInterface`): module `webroot/` pages run inside the manager, no separate WebUI APK.
- **Random package name + hidden identity**: package = `mvqxfh.lsihna.fvsdok`, label = **System Update**, no ksu fingerprints in the launcher.

## Signature — why the kernel accepts it

The v9c kernel registers a custom certificate via `apply_manager_signature_patch.py` (NonGKI_Kernel_Build_2nd repo, `v9c` branch):

```
EXPECTED_SIZE_CUSTOM_MANAGER  = 0x33a   (826 bytes)
EXPECTED_HASH_CUSTOM_MANAGER  = eac9123b4d9093377df677052ab3a6ecea7d99d81a58d5cf8853998bc443050d
```

This manager is signed with the matching key (keystore CN = "System Update"); the certificate was verified byte-exact inside the APK v2 signing block.

## Download

**[Latest release — tag `super-35184`](../../releases/download/super-35184/ReSukiSU_fa8311f632a215b5381ec644627c6198d1e8a13e_35184-arm64-v8a-release.apk)**

| | |
|---|---|
| versionCode | `35184` (identical to the kernel driver version) |
| versionName | `fa8311f632a215b5381ec644627c6198d1e8a13e` |
| SHA-256 | `bf8f6b489fb6b2944fd4b2f2ed98a47468dce2a83f7b25362be9c278c444a16a` |
| Size | 7,986,722 bytes |

## Install steps

1. Install the APK — it installs alongside the old manager (different package).
2. Open **System Update** → grant root (the kernel recognizes its signature immediately).
3. Verify: Settings shows all 5 toggles, Superuser profiles save without errors.
4. Uninstall the old manager.

## Rebuilding

Actions → **Rosemary Super Manager** → Run workflow (checks out Baka-SU/BakaSU @ fa8311f6, builds ksud via cargo-ndk, builds the manager, repacks via repack_apk_multi.py, signs from repo secrets).

- To rotate the package name: edit the `PKSU_PACKAGE_NAME` line in `build-super.yml`.
- To move to a newer source: edit the checkout `ref`.

## Files in this repo

- `.github/workflows/build-super.yml` — full build (ksud + manager + repack + signing).
- `.github/workflows/release-apk.yml` — publishes the APK artifact as a release.

## Update 2026-12-21 (2nd)

**New manager build on release `super-35184` (same cert `eac9123b`, 7,990,818 bytes, sha256 `9515cc1b…`):**

- **Dismiss checkbox**: under the unofficial-version banner on Home there is now a "Do not show this again" checkbox (persisted as `hide_unofficial_notice` in DataStore via `AppSettingsRepository`).
- **Auto patch script**: `super_manager_patch.py` at repo root — run by a CI step right after the BakaSU checkout (idempotent; adds imports + code + EN/AR strings).

## Kernel v9d — SUSFS v2.3.0 -> v2.4.0

In `NonGKI_Kernel_Build_2nd`, branch `v9d` (release `v9d`):

- **Full kernel-side upgrade**: `fs/susfs.c` (2181 lines) + `susfs.h`/`susfs_def.h` 3-way merged from upstream (`eba2a88a5ba3` -> `a82becbc2994`) keeping the 4.14 style (`i_state` instead of `i_mapping->flags`).
- **New feature**: priority UID filter (`CMD_SUSFS_SET_PRIORITY_UID_FILTER 0x60030`) with hooks in `kernel/sys.c` + `block/ioprio.c` and `CONFIG_KSU_SUSFS_PRIORITY_UID_FILTER=y`.
- **v9c reject fix**: `fs/proc/task_mmu.c` + `mm/memory.c` hunks regenerated against the real 4.14 tree = **zero rejects** (v9c silently missed the SUS_MAP/OPEN_REDIRECT /proc hooks).
- **Install**: same as v9c (AnyKernel3 from recovery or `fastboot flash boot`).

The manager now reports **SUSFS v2.4.0** straight from the kernel.

## Important fix: driver-matched manager (super-35262)

Discovered on-device: the v9c/v9d kernels ship driver **v4.1.0-7b65bde0-dirty (35262/UAPI 6)** — the older manager (35184/UAPI 4) was older than the driver = "Manager update required" + "Failed to grant root".

- Correct manager: **release `super-35262`** (built from Baka-SU/BakaSU @ `7b65bde0710b` — the same source as the kernel driver).
- Same certificate registered in the kernel (eac9123b, 826B) — byte-verified inside the APK signature.
- The "Do not show this again" checkbox is included too (patch v2 for the org.bakasu.bakasu paths).
- **Warning:** do NOT tap "New beta version is available" inside the manager — it installs the upstream manager and defeats the spoof.
