[app]

title = Apex Browser
package.name = apexbrowser
package.domain = org.apex

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt

version = 1.0.0

requirements = python3,kivy==2.3.0,pyjnius

orientation = portrait
fullscreen = 0

icon.filename = %(source.dir)s/assets/logo.png
presplash.filename = %(source.dir)s/assets/logo.png

android.presplash_color = #06040A
android.allow_backup = False
android.private_storage = True

android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_WIFI_STATE,CHANGE_NETWORK_STATE

android.api = 33
android.minapi = 24
android.ndk_api = 24
android.targetapi = 33
android.ndk = 25b

android.build_tools_version = 33.0.2
android.skip_update = True
android.accept_sdk_license = True

android.enable_androidx = True
android.gradle_dependencies = androidx.webkit:webkit:1.5.0

android.archs = arm64-v8a,armeabi-v7a

p4a.branch = v2024.01.21

[buildozer]

log_level = 2
warn_on_root = 0
