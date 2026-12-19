import re
M = "android/app/src/main/AndroidManifest.xml"
R = "android/app/src/main/res/"
import os
s = open(M, encoding="utf-8").read()
assert "<application" in s and "</application>" in s

perm = """<uses-permission android:name="android.permission.FOREGROUND_SERVICE"/>
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK"/>
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_DATA_SYNC"/>
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>
    <uses-permission android:name="android.permission.WAKE_LOCK"/>
    """
s = s.replace("<application", perm + "<application", 1)

# --- иконки: адаптивные, только XML ---
def circ(cx, cy, r): return f"M{cx-r},{cy} a{r},{r} 0 1,0 {2*r},0 a{r},{r} 0 1,0 {-2*r},0z"
def ell(cx, cy, rx, ry): return f"M{cx-rx},{cy} a{rx},{ry} 0 1,0 {2*rx},0 a{rx},{ry} 0 1,0 {-2*rx},0z"
def P(d, fill=None, stroke=None, w=0):
    a = f'<path android:pathData="{d}"'
    if fill: a += f' android:fillColor="{fill}"'
    if stroke: a += f' android:strokeColor="{stroke}" android:strokeWidth="{w}"'
    return a + "/>"

ICONS = [
    ("#0B0B10", [P(circ(54,54,26), stroke="#1ED760", w=7), P(circ(54,54,8), fill="#1ED760")]),
    ("#15151C", [P(circ(54,54,32), fill="#24242E"), P(circ(54,54,23), stroke="#3A3A48", w=2),
                 P(circ(54,54,12), fill="#CF42D7"), P(circ(54,54,3), fill="#15151C")]),
    ("#1B1140", [P(ell(54,54,32,11), stroke="#A78BFA", w=3), P(circ(54,54,15), fill="#FFB86B")]),
    ("#FF7A59", [P(circ(54,58,22), fill="#FFD166"), P("M0,64 h108 v44 h-108z", fill="#7A2E5E")]),
    ("#0F766E", [P(circ(44,72,9), fill="#FFFFFF"), P("M51,34 h5 v38 h-5z", fill="#FFFFFF"),
                 P("M56,34 q18,2 18,18 q-7,-9 -18,-10z", fill="#FFFFFF")]),
    ("#F4F2F7", [P(circ(54,54,26), stroke="#111111", w=7), P(circ(54,54,8), fill="#111111")]),
]
NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'
for d in ("drawable", "mipmap-anydpi-v26", "values"):
    os.makedirs(R + d, exist_ok=True)
colors = ""
for i, (bg, paths) in enumerate(ICONS):
    open(R + f"drawable/mm_fg_{i}.xml", "w").write(
        f'<vector {NS} android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">'
        + "".join(paths) + "</vector>")
    open(R + f"mipmap-anydpi-v26/ic_mm_{i}.xml", "w").write(
        f'<adaptive-icon {NS}><background android:drawable="@color/mm_bg_{i}"/><foreground android:drawable="@drawable/mm_fg_{i}"/></adaptive-icon>')
    colors += f'<color name="mm_bg_{i}">{bg}</color>'
open(R + "values/mm_icons.xml", "w").write(f"<resources>{colors}</resources>")

# MainActivity больше не запускается напрямую: запуск идёт через алиасы
s, n = re.subn(r'\s*<category android:name="android\.intent\.category\.LAUNCHER"\s*/>', "", s, count=1)
assert n == 1, "LAUNCHER не найден в манифесте"
aliases = ""
for i in range(len(ICONS)):
    aliases += (f'<activity-alias android:name="com.me.musicmover.Icon{i}" android:targetActivity="com.me.musicmover.MainActivity" '
                f'android:enabled="{"true" if i == 0 else "false"}" android:exported="true" '
                f'android:icon="@mipmap/ic_mm_{i}" android:roundIcon="@mipmap/ic_mm_{i}" android:label="@string/app_name">'
                '<intent-filter><action android:name="android.intent.action.MAIN"/>'
                '<category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity-alias>\n    ')

svc = ('<service android:name="com.me.musicmover.AudioService" android:exported="false" android:foregroundServiceType="mediaPlayback"/>\n    '
       '<service android:name="com.me.musicmover.DownloadService" android:exported="false" android:foregroundServiceType="dataSync"/>\n    ')
s = s.replace("</application>", svc + aliases + "</application>", 1)
open(M, "w", encoding="utf-8").write(s)
