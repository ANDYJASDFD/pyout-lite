[app]
title = PyOut Lite
package.name = pyoutlite
package.domain = com.andy
source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,wav,txt,svg,zip,obj,mtl,mpg,mp4,avi,json,glsl,gif,ogg,mp3,ttf,otf,ttc,rst,md,csv,ini,yaml,yml,xml,html,css,tmpl,ico,bmp,tga,dds,pkm,sql,db,frag,vert,fnt,pyx,pxd
source.exclude_dirs = bin,.buildozer,.github,kx
version = 0.9.5
requirements = python3,kivy==2.3.0,plyer,pyjnius,android,pygments,docutils,ffpyplayer
orientation = portrait
fullscreen = 0
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/presplash.png
android.presplash_color = #1c1f29
android.archs = arm64-v8a
android.api = 33
android.minapi = 24
android.ndk = 25b
android.accept_sdk_license = True
android.permissions = INTERNET,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,VIBRATE,CAMERA,READ_MEDIA_VIDEO,READ_MEDIA_IMAGES,READ_MEDIA_AUDIO,READ_EXTERNAL_STORAGE,MODIFY_AUDIO_SETTINGS,WAKE_LOCK
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
