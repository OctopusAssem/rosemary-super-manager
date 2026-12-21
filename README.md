# Super Manager — ReSukiSU v4.2.0-rc3 لمعالج rosemary (driver 35184)

> English version: [README.en.md](README.en.md)

مانجر ReSukiSU "Super" مبني من سورس **Baka-SU/BakaSU @ `fa8311f6` (v4.2.0-rc3)** بالضبط على نفس شجرة درايفر النواة **35184** التي تعمل على Redmi Note 10S (rosemary) بنواة v9c (BakaSU + SUSFS v2.3.0، NON-GKI 4.14).

## لماذا هذا المانجر؟

المانجر القديم (3.2.2-10-legacy) يعمل مع النواة لكن ABI الخاص به أقدم من درايفر النواة، وينتج خطأين:

| الخطأ | السبب | الحل هنا |
|---|---|---|
| `KernelSU: Unsupported profile version: 3` | المانجر القديم يرسل `app_profile` إصدار 3، والنواة تقبل 4 (حجم 776 بايت قبل v4) | هذا المانجر يتحدث **v4** ويقوم بترقية البروفايلات القديمة (v2/v3) تلقائيًا عبر `migrate_allowlist_profile` |
| `Error: Unknown feature: 4` | ksud القديم يعرّف IDs من 0 إلى 3 فقط | `feature.rs` هنا يدعم الخصائص الخمسة كاملة بما فيها `SelinuxHide = 4` (get/set/list/save/load/init) |

## ماذا يحتوي (بدون أي تعديل على السورس)

كل شيء مدمج أصلًا في شجرة `fa8311f6`:

- **داشبورد الخصائص الخمسة** في الإعدادات: `su_compat`, `kernel_umount`, `sulog`, `adb_root`, `selinux_hide` — مع حالة حية من النواة (supported/managed) وحفظ في `/data/adb/ksu/.feature_config` واسترجاع عند الإقلاع.
- **إدارة SUSFS v2.3.0 (sys_reboot ABI)**: واجهة كاملة لـ sus_path / sus_map / open_redirect / spoof_cmdline / sus_kstat / spoof_uname / status — والخصائص غير المدعومة في النواة تُعطّل نفسها تلقائيًا (لا نداءات v2.4+ مثل `set_sus_path_uid_filter` على نواة 2.3.0). متوافق 100% مع سكربتات `/data/adb/susfs4ksu/`.
- **ksud مدمج**: `lib/arm64-v8a/libksud.so` يُثبَّت في `/data/adb/ksu/bin/ksud` من المانجر تلقائيًا.
- **WebUI مدمج** (`WebUIActivity` + `WebViewInterface`): موديولات `webroot/` تعمل داخل المانجر بدون APK إضافي.
- **اسم حزمة عشوائي + هوية مخفية**: package = `mvqxfh.lsihna.fvsdok`، الاسم الظاهر = **System Update**، بدون أي بصمة ksu في اللانشر.

## التوقيع — لماذا تقبله النواة؟

نواة v9c تسجّل شهادة مخصصة عبر `apply_manager_signature_patch.py` (ريبو NonGKI_Kernel_Build_2nd، فرع v9c):

```
EXPECTED_SIZE_CUSTOM_MANAGER  = 0x33a   (826 bytes)
EXPECTED_HASH_CUSTOM_MANAGER  = eac9123b4d9093377df677052ab3a6ecea7d99d81a58d5cf8853998bc443050d
```

هذا المانجر مُوقَّع بنفس المفتاح (keystore: CN = "System Update")، وتم التحقق أن الشهادة موجودة حرفيًا byte-exact داخل بلوك توقيع الـ APK (v2 signing block).

## التحميل

**[آخر إصدار — release `super-35184`](../../releases/download/super-35184/ReSukiSU_fa8311f632a215b5381ec644627c6198d1e8a13e_35184-arm64-v8a-release.apk)**

| | |
|---|---|
| versionCode | `35184` (يساوي رقم درايفر النواة تمامًا) |
| versionName | `fa8311f632a215b5381ec644627c6198d1e8a13e` |
| SHA-256 | `bf8f6b489fb6b2944fd4b2f2ed98a47468dce2a83f7b25362be9c278c444a16a` |
| الحجم | 7,986,722 bytes |

## خطوات التركيب

1. ثبّت الـ APK — سيُثبَّت جنب المانجر القديم (package مختلف).
2. افتح **System Update** → امنحه صلاحية root (النواة تتعرف على بصمته فورًا).
3. تحقق: الإعدادات → 5 toggles ظاهرة، وبروفايلات السوبريوزر تُحفظ بدون أخطاء.
4. احذف المانجر القديم.

## إعادة البناء

Actions → **Rosemary Super Manager** → Run workflow (يعتمد checkout من Baka-SU/BakaSU @ fa8311f6 + cargo-ndk + repack_apk_multi.py + توقيع من أسرار الريبو).

- لتدوير اسم الحزمة: عدّل سطر `PKSU_PACKAGE_NAME` في `build-super.yml`.
- لتحديث السورس إلى إصدار أحدث: عدّل `ref` في خطوة checkout.

## ملفات هذا الريبو

- `.github/workflows/build-super.yml` — البناء الكامل (ksud + المانجر + repack + توقيع).
- `.github/workflows/release-apk.yml` — نشر الـ APK كـ release من الأرتيفاكت.

## تحديث 2026-12-21 (الثاني)

**إصدار المانجر الجديد بنسخة الكوميت:` super-35184` (نفس التوقيع `eac9123b`، حجم 7,990,818 بايت، sha256 `9515cc1b…`):**

- **خانة إخفاء التنبيه**: أسفل بطاقة «النسخة غير الرسمية» في الرئيسية صار فيه صندوق اختيار «لا تُظهر هذه الرسالة مرة أخرى» (منطّق `hide_unofficial_notice` في DataStore عبر `AppSettingsRepository`).
- **باتش سكربت تلقائي**: `super_manager_patch.py` في جذر الريبو — تُشغّله خطوة CI بعد checkout من BakaSU مباشرة (idempotent، يضيف الـ imports + الكود + النصوص EN/AR).

## نواة v9d — SUSFS v2.3.0 ← v2.4.0

في مستودع `NonGKI_Kernel_Build_2nd` فرع `v9d` (ريليز `v9d`):

- **ترقية kernel-side كاملة**: `fs/susfs.c` (2181 سطر) + `susfs.h`/`susfs_def.h` مدموجة 3-way من upstream (`eba2a88a5ba3` ← `a82becbc2994`) مع الحفاظ على ستايل 4.14 (`i_state` بدل `i_mapping->flags`).
- **ميزة جديدة**: فلتر أولوية UID (`CMD_SUSFS_SET_PRIORITY_UID_FILTER 0x60030`) مع hooks في `kernel/sys.c` و`block/ioprio.c` و`CONFIG_KSU_SUSFS_PRIORITY_UID_FILTER=y`.
- **إصلاح رفوض v9c**: hunks الـ`fs/proc/task_mmu.c` و`mm/memory.c` أُعيد توليدها على شجرة 4.14 الحقيقية = **صفر رفض** (كانت ميزات SUS_MAP/OPEN_REDIRECT في /proc مخفية عن v9c).
- **التركيب**: نفس طريقة v9c (AnyKernel3 من الريكفري أو `fastboot flash boot`).

المانجر يعرض الآن **SUSFS v2.4.0** من النواة مباشرة.

## تصحيح مهم: المانجر المطابق للدريفر (super-35262)

اكتشاف من الجهاز: نواة v9c/v9d يوجد فيها دريفر **v4.1.0-7b65bde0-dirty (35262/UAPI 6)** — المانجر القديم (35184/UAPI 4) كان أقدم منه = «Manager update required» + «Failed to grant root».

- المانجر الصحيح: **release `super-35262`** (بُني من Baka-SU/BakaSU @ `7b65bde0710b` — نفس مصدر دريفر النواة).
- نفس الشهادة المسجّلة في النواة (eac9123b، 826B) — مؤكّدة بالبايت داخل توقيع الـAPK.
- خانة «لا تُظهر هذه الرسالة مرة أخرى» موجودة أيضًا (الباتش v2 لمسارات org.bakasu.bakasu).
- **مهم:** لا تضغط على «New beta version is available» داخل المانجر — ده ينزّل المانجر الرسمي ويفضح التمويه.
