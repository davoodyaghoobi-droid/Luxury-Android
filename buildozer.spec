[app]
title = Luxury
package.name = luxury
package.domain = org.example
source.dir = .
source.include_exts = py,kv,png,jpg,ttf,db
version = 1.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1

[android]
android.api =  python
android.minapi = 23
android.archs = arm64-v8a, armeabi-v7a
