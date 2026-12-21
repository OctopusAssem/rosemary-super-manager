#!/usr/bin/env python3
"""Apply the rosemary Super Manager patch to the ReSukiSU manager source.

Adds a dismiss checkbox ("Don't show this again") under the unofficial-manager
warning banner on the home page. Persisted via AppSettingsRepository (DataStore),
key: hide_unofficial_notice. Idempotent: re-running is a no-op.
"""
import sys

HOME = 'manager/app/src/main/java/com/resukisu/resukisu/ui/screen/main/HomePage.kt'
STRINGS = 'manager/app/src/main/res/values/strings.xml'
STRINGS_AR = 'manager/app/src/main/res/values-ar/strings.xml'


def patch_file(path, replacements):
    with open(path, encoding='utf-8') as f:
        src = f.read()
    for old, new in replacements:
        if new in src:
            print(f'[skip] {path}: already patched')
            return
        if old not in src:
            print(f'[FAIL] anchor not found in {path}')
            sys.exit(1)
        src = src.replace(old, new, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(src)
    print(f'[ok] patched {path}')


# ---- 1) HomePage.kt: needed imports (clickable = extension, must be imported) ----
patch_file(HOME, [(
    'import android.content.Context\nimport android.content.Intent',
    'import android.content.Context\nimport android.content.Intent\n'
    '\nimport androidx.compose.foundation.clickable\n'
    'import com.resukisu.resukisu.data.AppSettingsRepository'
)])

# ---- 2) HomePage.kt: dismissible unofficial-signature banner ----
OLD_BANNER = """                    if (!uiState.systemStatus.isOfficialSignature) {
                        WarningCard(
                            message = stringResource(
                                R.string.unofficial_version_notice,
                                stringResource(R.string.app_name)
                            ),
                            icon = {
                                Icon(
                                    imageVector = Icons.TwoTone.Error,
                                    contentDescription = null,
                                    tint = MaterialTheme.colorScheme.onErrorContainer,
                                    modifier = Modifier.size(18.dp)
                                )
                            }
                        )
                        Spacer(modifier = Modifier.height(10.dp))
                    }
"""

REAL_NEW_BANNER = """                    if (!uiState.systemStatus.isOfficialSignature) {
                        val appSettingsRepository = androidx.compose.runtime.remember {
                            org.koin.core.context.GlobalContext.get().get<AppSettingsRepository>()
                        }
                        val hideUnofficialNotice = androidx.compose.runtime.remember {
                            androidx.compose.runtime.mutableStateOf(
                                appSettingsRepository.getBoolean("hide_unofficial_notice", false)
                            )
                        }
                        if (!hideUnofficialNotice.value) {
                            WarningCard(
                                message = stringResource(
                                    R.string.unofficial_version_notice,
                                    stringResource(R.string.app_name)
                                ),
                                icon = {
                                    Icon(
                                        imageVector = Icons.TwoTone.Error,
                                        contentDescription = null,
                                        tint = MaterialTheme.colorScheme.onErrorContainer,
                                        modifier = Modifier.size(18.dp)
                                    )
                                }
                            )
                            androidx.compose.foundation.layout.Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .height(32.dp)
                                    .clickable {
                                        appSettingsRepository.putBoolean("hide_unofficial_notice", true)
                                        hideUnofficialNotice.value = true
                                    },
                                verticalAlignment = androidx.compose.ui.Alignment.CenterVertically
                            ) {
                                androidx.compose.material3.Checkbox(
                                    checked = hideUnofficialNotice.value,
                                    onCheckedChange = {
                                        appSettingsRepository.putBoolean("hide_unofficial_notice", true)
                                        hideUnofficialNotice.value = true
                                    }
                                )
                                androidx.compose.material3.Text(
                                    text = stringResource(R.string.home_hide_unofficial_notice),
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                        }
                        Spacer(modifier = Modifier.height(10.dp))
                    }
"""

patch_file(HOME, [(OLD_BANNER, REAL_NEW_BANNER)])

# ---- 3) strings (EN default) ----
patch_file(STRINGS, [(
    '<string name="unofficial_version_notice">',
    "<string name=\"home_hide_unofficial_notice\">Don&apos;t show this again</string>\n"
    '    <string name="unofficial_version_notice">'
)])

# ---- 4) strings (AR) ----
patch_file(STRINGS_AR, [(
    '<string name="unofficial_version_notice">',
    '<string name="home_hide_unofficial_notice">\u0644\u0627 \u062a\u064f\u0638\u0647\u0631 \u0647\u0630\u0647 \u0627\u0644\u0631\u0633\u0627\u0644\u0629 \u0645\u0631\u0629 \u0623\u062e\u0631\u0649</string>\n'
    '    <string name="unofficial_version_notice">'
)])

print('[done] super manager patch applied')
