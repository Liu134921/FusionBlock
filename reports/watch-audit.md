# 「关注」组全量清单

来源：reports/FusionBlock-Ads-CHECK.txt 的 watch 段 + FusionBlock-Ads.txt 的||规则。
每组给出被拦的全部子域。「嫌疑」列是名字看起来像功能入口、需要人工确认的那些。

判定标准（按顺序）：
1. 有 HTTP 响应（403/405/400/503 都算服务在）→ 功能入口，进 cn_protect；
2. 只有 CNAME 落点指向业务域（图片/邮件/视频 CDN）→ 记录但标“待实测”；
3. 名字含 ad/adx/log/track/stat 且域名属于广告投放体系 → 广告端点，不动；
4. 都没有 → 未判定，留在表里等下一轮。

| 品牌 | 域名 | 报告点名 | 实际被拦 | 已保护 | 嫌疑未判 |
|---|---|---|---|---|---|
| 微信 | `weixin.qq.com` | 1 | 4 | 2 | 0 |
| QQ | `qzone.qq.com` | 1 | 1 | 0 | 0 |
| 淘宝天猫 | `taobao.com` | 72 | 80 | 1 | 5 |
| 淘宝天猫 | `alicdn.com` | 22 | 33 | 0 | 33 |
| 京东 | `jd.com` | 40 | 44 | 1 | 5 |
| 京东 | `360buyimg.com` | 1 | 2 | 1 | 2 |
| B站 | `bilibili.com` | 4 | 4 | 0 | 0 |
| 抖音 | `byteimg.com` | 3 | 3 | 0 | 3 |
| 抖音 | `amemv.com` | 10 | 11 | 0 | 0 |
| 网易云 | `music.163.com` | 2 | 7 | 3 | 0 |
| 网易云 | `126.net` | 10 | 17 | 7 | 3 |
| 高德地图 | `amap.com` | 7 | 8 | 2 | 8 |
| 系统服务 | `coloros.com` | 22 | 22 | 1 | 2 |
| 系统服务 | `heytapmobi.com` | 44 | 47 | 2 | 9 |
| 系统服务 | `oppomobile.com` | 5 | 6 | 3 | 0 |
| 小米 | `mi.com` | 44 | 46 | 2 | 1 |
| 小米 | `xiaomi.com` | 76 | 86 | 0 | 15 |
| 小米 | `xiaomi.net` | 12 | 12 | 0 | 2 |
| vivo | `vivo.com` | 3 | 3 | 0 | 0 |
| vivo | `vivo.com.cn` | 35 | 36 | 0 | 19 |
| 荣耀 | `hihonor.com` | 6 | 6 | 0 | 0 |

合计：被拦子域 478，已在保护里的 25，启发式嫌疑 107

## 需要人工确认的子域（已处理 = 已在 cn_protect 里）

### 淘宝天猫 / `taobao.com`
- `||accscdn.m.taobao.com^`  [未判定]
- `||audid-api-sg.taobao.com^`  [未判定]
- `||baichuan-sdk.taobao.com^`  [未判定]
- `||nbsdk-baichuan.taobao.com^`  [未判定]
- `||sdkinit.taobao.com^`  [未判定]

### 淘宝天猫 / `alicdn.com`
- `||ae01.alicdn.com^$app=yqtrack.app`  [未判定]
- `||aecpm.alicdn.com^`  [未判定]
- `||afp.alicdn.com^`  [未判定]
- `||afpmm.alicdn.com^`  [未判定]
- `||alicdn.com^$domain=1024li.com|11papapa.com|1avlang.com|2334n.com|51dll.com|52kpop.com|5xx44.com|5xx77.com|63ef.com|69t41.com|7mav2.com|99a21.com|99a25.com|acglover.me|aotu101.com|camelliadali.com|ccxx99.com|haicao32.com|jb51.net|jitapu.com|junying.com|lady3.xyz|lookpian.com|ppx116.com|qqtenglong.com|qyl00.com|qyl222.com|runoob.com|sodu.cc|spqi.xyz|supfree.net|thztv.cc|thzx.cc|tv4.cc|viidii.info|wenkuxiazai.com|xin99r3.com|xin99r4.com|xingzhiyin44.com|yeyemo6.com|yuese46.com|yzz12.com|zhuankezhijia.com`  [未判定]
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

### 京东 / `jd.com`
- `||dd-static.jd.com^$image,domain=subaibai.com`  [未判定]
- `||dgstatic.jd.com^`  [未判定]
- `||img-x.jd.com^`  [未判定]
- `||jpushjd.m.jd.com^`  [未判定]
- `||mapi.m.jd.com^`  [未判定]

### 京东 / `360buyimg.com`
- `||360buyimg.com^$domain=chdbits.co|qianggou5.com`  [未判定]
- `||img1.360buyimg.com^$app=com.hunantv.imgo.activity`  [未判定]

### 抖音 / `byteimg.com`
- `||*-ad-sign.byteimg.com^`  [未判定]
- `||p*-ad-sign.byteimg.com^`  [未判定]
- `||p3-ad-sign.byteimg.com^`  [未判定]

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
- `||cdn-exp-sg-recommend.pt.xiaomi.com^`  [未判定]
- `||cdn.exp.xiaomi.com^`  [未判定]
- `||cdn.fds.api.xiaomi.com^`  [未判定]
- `||globalvideo.cdn.pandora.intl.xiaomi.com^`  [未判定]
- `||image.cdn.pandora.xiaomi.com^`  [未判定]
- `||mishop.cdn.pandora.xiaomi.com^`  [未判定]
- `||ruvideo.cdn.pandora.intl.xiaomi.com^`  [未判定]
- `||sdkconfig.eu.xiaomi.com^`  [未判定]
- `||sdkconfig.india.xiaomi.com^`  [未判定]
- `||sdkconfig.intl.xiaomi.com^`  [未判定]
- `||sdkconfig.rus.xiaomi.com^`  [未判定]
- `||sdkconfig.xiaomi.com^`  [未判定]
- `||video.intl.xiaomi.com^`  [未判定]
- `||video.market.xiaomi.com^`  [未判定]

### 小米 / `xiaomi.net`
- `||lxcdn.dl.files.xiaomi.net^`  [未判定]
- `||sec-cdn.static.xiaomi.net^`  [未判定]

### vivo / `vivo.com.cn`
- `||*tsdk.vivo.com.cn^`  [未判定]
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

