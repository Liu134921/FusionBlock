# 「关注」组全量清单

来源：reports/FusionBlock-Ads-Neon-CHECK.txt 的 watch 段 + FusionBlock-Ads-Neon.txt 的域名规则。
每组给出被拦的全部子域。「嫌疑」列是名字看起来像功能入口、需要人工确认的那些。

判定标准（按顺序）：
1. 有 HTTP 响应（403/405/400/503 都算服务在）→ 功能入口，进 cn_protect；
2. 只有 CNAME 落点指向业务域（图片/邮件/视频 CDN）→ 记录但标“待实测”；
3. 名字含 ad/adx/log/track/stat 且域名属于广告投放体系 → 广告端点，不动；
4. 都没有 → 未判定，留在表里等下一轮。

| 品牌 | 域名 | 报告点名 | 实际被拦 | 已保护 | 嫌疑未判 |
|---|---|---|---|---|---|
| 微信 | `weixin.qq.com` | 1 | 4 | 2 | 0 |
| QQ | `qzone.qq.com` | 2 | 2 | 1 | 1 |
| 支付宝 | `alipay.com` | 4 | 9 | 1 | 9 |
| 淘宝天猫 | `taobao.com` | 76 | 118 | 1 | 5 |
| 淘宝天猫 | `alicdn.com` | 22 | 32 | 0 | 32 |
| 京东 | `jd.com` | 43 | 49 | 1 | 5 |
| B站 | `bilibili.com` | 6 | 68 | 0 | 4 |
| 抖音 | `byteimg.com` | 4 | 40 | 0 | 40 |
| 抖音 | `amemv.com` | 15 | 160 | 0 | 16 |
| 网易云 | `music.163.com` | 2 | 8 | 3 | 0 |
| 网易云 | `126.net` | 11 | 18 | 7 | 3 |
| 高德地图 | `amap.com` | 7 | 8 | 2 | 8 |
| 系统服务 | `coloros.com` | 22 | 22 | 1 | 2 |
| 系统服务 | `heytapmobi.com` | 44 | 47 | 2 | 9 |
| 系统服务 | `oppomobile.com` | 7 | 8 | 3 | 0 |
| 小米 | `mi.com` | 52 | 55 | 2 | 1 |
| 小米 | `xiaomi.com` | 153 | 169 | 0 | 29 |
| 小米 | `xiaomi.net` | 14 | 14 | 0 | 3 |
| vivo | `vivo.com` | 3 | 3 | 0 | 0 |
| vivo | `vivo.com.cn` | 35 | 36 | 0 | 19 |
| 荣耀 | `hihonor.com` | 6 | 6 | 0 | 0 |

合计：被拦子域 876，已在保护里的 26，启发式嫌疑 186

## 需要人工确认的子域（已处理 = 已在 cn_protect 里）

### QQ / `qzone.qq.com`
- `||mapp.qzone.qq.com^`  [未判定]

### 支付宝 / `alipay.com`
- `||adgw.alipay.com^`  [未判定]
- `||amdc-thirdparty.alipay.com^`  [未判定]
- `||amdc.alipay.com^`  [未判定]
- `||collect.alipay.com^`  [未判定]
- `||imdap-sea.alipay.com^`  [未判定]
- `||loggw-ex.alipay.com^`  [未判定]
- `||loggw-exsdk.alipay.com^`  [未判定]
- `||loggw.alipay.com^`  [未判定]
- `||openmonitor.alipay.com^`  [未判定]

### 淘宝天猫 / `taobao.com`
- `||accscdn.m.taobao.com^`  [未判定]
- `||audid-api-sg.taobao.com^`  [未判定]
- `||baichuan-sdk.taobao.com^`  [未判定]
- `||nbsdk-baichuan.taobao.com^`  [未判定]
- `||sdkinit.taobao.com^`  [未判定]

### 淘宝天猫 / `alicdn.com`
- `||aecpm.alicdn.com^`  [未判定]
- `||afp.alicdn.com^`  [未判定]
- `||afpmm.alicdn.com^`  [未判定]
- `||alimama.alicdn.com^`  [未判定]
- `||asearch.alicdn.com^`  [未判定]
- `||atanx.alicdn.com^`  [未判定]
- `||atanx2.alicdn.com^`  [未判定]
- `||baichuan-sdk.alicdn.com^`  [未判定]
- `||dorangesource.alicdn.com^`  [未判定]
- `||gen.alicdn.com^`  [未判定]
- `||gma.alicdn.com^`  [未判定]
- `||gtmsdd.alicdn.com^`  [未判定]
- `||handycam.alicdn.com^`  [未判定]
- `||ilce.alicdn.com^`  [未判定]
- `||kb-render.alicdn.com^`  [未判定]
- `||nbsdk-baichuan.alicdn.com^`  [未判定]
- `||proxy-mob-cld.alicdn.com^`  [未判定]
- `||strip.alicdn.com^`  [未判定]
- `||tce.alicdn.com^`  [未判定]
- `||umc.danuoyi.alicdn.com^`  [未判定]
- `||unidesk.alicdn.com^`  [未判定]
- `||ae01.alicdn.com^$app=yqtrack.app`  [未判定]
- `||alicdn.com^$domain=1avlang.com|51dll.com|52kpop.com|63ef.com|69t41.com|7mav2.com|aotu101.com|dytt.com|hanfan.cc|jb51.net|jitapu.com|junying.com|jvhao.com|magnet2048.com|qingmanyong.com|supfree.net|thztv.cc|wenkuxiazai.com|xiaomingming.org`  [未判定]
- `||alicdn.com^$domain=1avlang.com|51dll.com|52kpop.com|63ef.com|7mav2.com|aotu101.com|dytt.com|hanfan.cc|jb51.net|jitapu.com|junying.com|jvhao.com|magnet2048.com|qingmanyong.com|supfree.net|thztv.cc|wenkuxiazai.com|xiaomingming.org`  [未判定]
- `||alicdn.com^$domain=2c2.website|2p8.space|adultgao.com|caopop.com|caoporn.com|caouoo.com|caox.cc|h3e.pw|h3y.pw|k88.club|me88.pw|p5p.space|se88.space|t2p.space|tb001.xyz|te88.pw|vwan.xyz|xhao1.com`  [未判定]
- `||alicdn.com^$domain=99re.com`  [未判定]
- `||alicdn.com^$domain=m.petdianping.com|m.6080w.com`  [未判定]
- `||alicdn.com^$domain=pianba.net`  [未判定]
- `||alicdn.com^$domain=t66y.com`  [未判定]
- `||alicdn.com^$image,domain=m.k1k.cc|thcdy.co|27k.cc|1024pa.com|hg6384.com-www.6u7u.com|dy686.net`  [未判定]
- `||alicdn.com^*_!!3361094544.`  [未判定]
- `||alicdn.com^*yksdk/*sdk.js$script,domain=youku.com`  [未判定]

### 京东 / `jd.com`
- `||dgstatic.jd.com^`  [未判定]
- `||img-x.jd.com^`  [未判定]
- `||jpushjd.m.jd.com^`  [未判定]
- `||mapi.m.jd.com^`  [未判定]
- `||dd-static.jd.com^$image,domain=subaibai.com`  [未判定]

### B站 / `bilibili.com`
- `||data.bilibili.com^$media,redirect=noopmp4-1s`  [未判定]
- `||interface.bilibili.com^$media,redirect=noopmp4-1s`  [未判定]
- `||miniapp.bilibili.com^$media,redirect=noopmp4-1s`  [未判定]
- `||tracker.chat.bilibili.com^$media,redirect=noopmp4-1s`  [未判定]

### 抖音 / `byteimg.com`
- `||*-ad-sign.byteimg.com^$document,redirect=empty`  [未判定]
- `||*-ad-sign.byteimg.com^$font,redirect=empty`  [未判定]
- `||*-ad-sign.byteimg.com^$image,redirect=1x1-transparent.gif`  [未判定]
- `||*-ad-sign.byteimg.com^$media,redirect=noopmp4-1s`  [未判定]
- `||*-ad-sign.byteimg.com^$other,redirect=empty`  [未判定]
- `||*-ad-sign.byteimg.com^$ping,redirect=empty`  [未判定]
- `||*-ad-sign.byteimg.com^$script,redirect=noopjs`  [未判定]
- `||*-ad-sign.byteimg.com^$stylesheet,redirect=noopcss`  [未判定]
- `||*-ad-sign.byteimg.com^$subdocument,redirect=noopframe`  [未判定]
- `||*-ad-sign.byteimg.com^$xmlhttprequest,redirect=noopjson`  [未判定]
- `||p*-ad-sign.byteimg.com^$document,redirect=empty`  [未判定]
- `||p*-ad-sign.byteimg.com^$font,redirect=empty`  [未判定]
- `||p*-ad-sign.byteimg.com^$image,redirect=1x1-transparent.gif`  [未判定]
- `||p*-ad-sign.byteimg.com^$media,redirect=noopmp4-1s`  [未判定]
- `||p*-ad-sign.byteimg.com^$other,redirect=empty`  [未判定]
- `||p*-ad-sign.byteimg.com^$ping,redirect=empty`  [未判定]
- `||p*-ad-sign.byteimg.com^$script,redirect=noopjs`  [未判定]
- `||p*-ad-sign.byteimg.com^$stylesheet,redirect=noopcss`  [未判定]
- `||p*-ad-sign.byteimg.com^$subdocument,redirect=noopframe`  [未判定]
- `||p*-ad-sign.byteimg.com^$xmlhttprequest,redirect=noopjson`  [未判定]
- `||p1-feedback.byteimg.com^$document,redirect=empty`  [未判定]
- `||p1-feedback.byteimg.com^$font,redirect=empty`  [未判定]
- `||p1-feedback.byteimg.com^$image,redirect=1x1-transparent.gif`  [未判定]
- `||p1-feedback.byteimg.com^$media,redirect=noopmp4-1s`  [未判定]
- `||p1-feedback.byteimg.com^$other,redirect=empty`  [未判定]
- `||p1-feedback.byteimg.com^$ping,redirect=empty`  [未判定]
- `||p1-feedback.byteimg.com^$script,redirect=noopjs`  [未判定]
- `||p1-feedback.byteimg.com^$stylesheet,redirect=noopcss`  [未判定]
- `||p1-feedback.byteimg.com^$subdocument,redirect=noopframe`  [未判定]
- `||p1-feedback.byteimg.com^$xmlhttprequest,redirect=noopjson`  [未判定]
- `||p3-ad-sign.byteimg.com^$document,redirect=empty`  [未判定]
- `||p3-ad-sign.byteimg.com^$font,redirect=empty`  [未判定]
- `||p3-ad-sign.byteimg.com^$image,redirect=1x1-transparent.gif`  [未判定]
- `||p3-ad-sign.byteimg.com^$media,redirect=noopmp4-1s`  [未判定]
- `||p3-ad-sign.byteimg.com^$other,redirect=empty`  [未判定]
- `||p3-ad-sign.byteimg.com^$ping,redirect=empty`  [未判定]
- `||p3-ad-sign.byteimg.com^$script,redirect=noopjs`  [未判定]
- `||p3-ad-sign.byteimg.com^$stylesheet,redirect=noopcss`  [未判定]
- `||p3-ad-sign.byteimg.com^$subdocument,redirect=noopframe`  [未判定]
- `||p3-ad-sign.byteimg.com^$xmlhttprequest,redirect=noopjson`  [未判定]

### 抖音 / `amemv.com`
- `||log*-misc-lf.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||log*-misc-lq.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||log.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||log0-misc-alinc2.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||log0-misc-hl.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||log0-misc-lf.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||log0-misc-lq.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||log3-misc-lf.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||log3-misc-lq.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||log5-misc-hl.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||log5-misc-lf.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||log5-misc-lq.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||logbk.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||rtlog3-applog-hl.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||rtlog3-applog-lf.amemv.com^$media,redirect=noopmp4-1s`  [未判定]
- `||rtlog3-applog-lq.amemv.com^$media,redirect=noopmp4-1s`  [未判定]

### 网易云 / `126.net`
- `||iadmusicmatvideo.music.126.net^`  [未判定]
- `||news.push.126.net^`  [未判定]
- `||pimg1.126.net^`  [未判定]

### 高德地图 / `amap.com`
- `||adashx.ut.amap.com^`  [未判定]
- `||cgicol.amap.com^`  [未判定]
- `||dualstack-cgicol.amap.com^`  [未判定]
- `||dualstack-logs.amap.com^`  [未判定]
- `||h-adashx.ut.amap.com^`  [未判定]
- `||logs.amap.com^`  [未判定]
- `||optimus-ads.amap.com^`  [未判定]
- `||v6-adashx.ut.amap.com^`  [未判定]

### 系统服务 / `coloros.com`
- `||moa-upload-online-in.coloros.com^`  [未判定]
- `||moa-upload-online.coloros.com^`  [未判定]

### 系统服务 / `heytapmobi.com`
- `||api-cn.cdo.heytapmobi.com^`  [未判定]
- `||api-gl.cdo.heytapmobi.com^`  [未判定]
- `||api-id.game.heytapmobi.com^`  [未判定]
- `||api-id.theme.heytapmobi.com^`  [未判定]
- `||dcintl.push.heytapmobi.com^`  [未判定]
- `||device-ups.push.heytapmobi.com^`  [未判定]
- `||obus-jssdk-cn.heytapmobi.com^`  [未判定]
- `||push-ads-cn.heytapmobi.com^`  [未判定]
- `||userprofile.push.heytapmobi.com^`  [未判定]

### 小米 / `mi.com`
- `||video.kts.g.mi.com^`  [未判定]

### 小米 / `xiaomi.com`
- `||appstore.cdn.pandora.xiaomi.com^`  [未判定]
- `||awsusor0-cdn.fds-ssl.api.xiaomi.com^`  [未判定]
- `||callback.xmpush.xiaomi.com^`  [未判定]
- `||cdn-exp-sg-recommend.pt.xiaomi.com^`  [未判定]
- `||cdn.exp.xiaomi.com^`  [未判定]
- `||cdn.fds-ssl.api.xiaomi.com^`  [未判定]
- `||cdn.fds.api.xiaomi.com^`  [未判定]
- `||emq.xmpush.xiaomi.com^`  [未判定]
- `||file.cdn.mvideo.xiaomi.com^`  [未判定]
- `||gallery.cdn.pandora.xiaomi.com^`  [未判定]
- `||globalvideo.cdn.pandora.intl.xiaomi.com^`  [未判定]
- `||image.cdn.mvideo.xiaomi.com^`  [未判定]
- `||image.cdn.pandora.xiaomi.com^`  [未判定]
- `||media.pre.pandora.xiaomi.com^`  [未判定]
- `||mishop.cdn.pandora.xiaomi.com^`  [未判定]
- `||ota.cdn.pandora.xiaomi.com^`  [未判定]
- `||package.cdn.pandora.xiaomi.com^`  [未判定]
- `||ruvideo.cdn.pandora.intl.xiaomi.com^`  [未判定]
- `||sandbox.xmpush.xiaomi.com^`  [未判定]
- `||sdkconfig.eu.xiaomi.com^`  [未判定]
- `||sdkconfig.india.xiaomi.com^`  [未判定]
- `||sdkconfig.intl.xiaomi.com^`  [未判定]
- `||sdkconfig.rus.xiaomi.com^`  [未判定]
- `||sdkconfig.xiaomi.com^`  [未判定]
- `||static.game.xiaomi.com^`  [未判定]
- `||tj1.stagingouter.pay.xiaomi.com^`  [未判定]
- `||video.intl.xiaomi.com^`  [未判定]
- `||video.market.xiaomi.com^`  [未判定]
- `||vip-api.xmpush.xiaomi.com^`  [未判定]

### 小米 / `xiaomi.net`
- `||lxcdn.dl.files.xiaomi.net^`  [未判定]
- `||mlog.search.xiaomi.net^`  [未判定]
- `||sec-cdn.static.xiaomi.net^`  [未判定]

### vivo / `vivo.com.cn`
- `||adnetstatic.vivo.com.cn^`  [未判定]
- `||adsdk.vivo.com.cn^`  [未判定]
- `||adsstatic.vivo.com.cn^`  [未判定]
- `||adxstatic.vivo.com.cn^`  [未判定]
- `||appstore-trace-h5sdk.vivo.com.cn^`  [未判定]
- `||brandadsstatic.vivo.com.cn^`  [未判定]
- `||monitor-stsdk.vivo.com.cn^`  [未判定]
- `||onrt-stsdk.vivo.com.cn^`  [未判定]
- `||ort-stsdk.vivo.com.cn^`  [未判定]
- `||pnrt-stsdk.vivo.com.cn^`  [未判定]
- `||prt-stsdk.vivo.com.cn^`  [未判定]
- `||st-ads-jssdk.vivo.com.cn^`  [未判定]
- `||stnetsdk.appstore.vivo.com.cn^`  [未判定]
- `||stnetsdk.vivo.com.cn^`  [未判定]
- `||stsdk.vivo.com.cn^`  [未判定]
- `||trace-h5sdk.vivo.com.cn^`  [未判定]
- `||uapi-ads.vivo.com.cn^`  [未判定]
- `||vcardsdkservice.vivo.com.cn^`  [未判定]
- `||*tsdk.vivo.com.cn^`  [未判定]

