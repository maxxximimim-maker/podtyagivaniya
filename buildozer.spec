
[app]

title = Подтягивания
package.name = podtyagivaniya
package.domain = org.maxim

source.dir = .
source.include_exts = py,json,png,jpg,kv

version = 1.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.permissions =
android.api = 36
android.ndk = 29
android.ndk_api = 24
p4a.branch = develop
android.minapi = 24
android.archs = arm64-v8a
android.sdk_path = /usr/local/lib/android/sdk
android.skip_update = True

[buildozer]

log_level = 2
warn_on_root = 1
