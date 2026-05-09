export type UniPosition = { latitude: number; longitude: number }

const PI = Math.PI
const A = 6378245.0
const EE = 0.00669342162296594323

function outOfChina(lat: number, lng: number) {
  return lng < 72.004 || lng > 137.8347 || lat < 0.8293 || lat > 55.8271
}

function transformLat(x: number, y: number) {
  let ret = -100.0 + 2.0 * x + 3.0 * y + 0.2 * y * y + 0.1 * x * y + 0.2 * Math.sqrt(Math.abs(x))
  ret += (20.0 * Math.sin(6.0 * x * PI) + 20.0 * Math.sin(2.0 * x * PI)) * 2.0 / 3.0
  ret += (20.0 * Math.sin(y * PI) + 40.0 * Math.sin(y / 3.0 * PI)) * 2.0 / 3.0
  ret += (160.0 * Math.sin(y / 12.0 * PI) + 320 * Math.sin(y * PI / 30.0)) * 2.0 / 3.0
  return ret
}

function transformLng(x: number, y: number) {
  let ret = 300.0 + x + 2.0 * y + 0.1 * x * x + 0.1 * x * y + 0.1 * Math.sqrt(Math.abs(x))
  ret += (20.0 * Math.sin(6.0 * x * PI) + 20.0 * Math.sin(2.0 * x * PI)) * 2.0 / 3.0
  ret += (20.0 * Math.sin(x * PI) + 40.0 * Math.sin(x / 3.0 * PI)) * 2.0 / 3.0
  ret += (150.0 * Math.sin(x / 12.0 * PI) + 300.0 * Math.sin(x / 30.0 * PI)) * 2.0 / 3.0
  return ret
}

function wgs84ToGcj02(lat: number, lng: number): UniPosition {
  if (outOfChina(lat, lng)) {
    return { latitude: lat, longitude: lng }
  }

  let dLat = transformLat(lng - 105.0, lat - 35.0)
  let dLng = transformLng(lng - 105.0, lat - 35.0)
  const radLat = lat / 180.0 * PI
  let magic = Math.sin(radLat)
  magic = 1 - EE * magic * magic
  const sqrtMagic = Math.sqrt(magic)
  dLat = (dLat * 180.0) / ((A * (1 - EE)) / (magic * sqrtMagic) * PI)
  dLng = (dLng * 180.0) / (A / sqrtMagic * Math.cos(radLat) * PI)
  return { latitude: lat + dLat, longitude: lng + dLng }
}

/**
 * 系统定位在部分 App 运行环境不支持 gcj02，因此先取 wgs84，再转成腾讯地图逆地理需要的 gcj02。
 * 先高精度 GPS（较长等待，适合室外）；失败再试网络/低精度（室内更易成功）。
 */
export function getUniLocation(): Promise<UniPosition> {
  return new Promise((resolve, reject) => {
    uni.getLocation({
      type: 'wgs84',
      isHighAccuracy: true,
      highAccuracyExpireTime: 20000,
      success: (pos) => resolve(wgs84ToGcj02(pos.latitude, pos.longitude)),
      fail: (err1) => {
        uni.getLocation({
          type: 'wgs84',
          isHighAccuracy: false,
          success: (pos) => resolve(wgs84ToGcj02(pos.latitude, pos.longitude)),
          fail: (err2) => {
            reject(err2?.errMsg ? err2 : err1)
          }
        })
      }
    })
  })
}

/**
 * uni.getLocation 失败时提示原因，并引导打开系统权限（App 端 openAppAuthorizeSetting）。
 */
export function onGetLocationFail(err?: { errMsg?: string }) {
  const raw = err?.errMsg ?? ''
  const denied =
    /auth deny|authorize|permission|权限|未授权|用户拒绝|denied|no permission/i.test(raw)

  const preciseHint =
    '若权限已开启仍失败：请在应用「位置」权限里打开「精确位置」，并确认系统「定位服务」总开关已开；室内可到窗边/室外再试，或使用「地图选点」。'

  const content = denied
    ? '请在系统设置中为本应用打开「位置」权限，并开启手机定位（GPS）。也可使用「地图选点」。'
    : raw
      ? `${raw}\n\n${preciseHint}`
      : preciseHint

  uni.showModal({
    title: '定位失败',
    content,
    confirmText: '去设置',
    cancelText: '取消',
    success: (res) => {
      if (!res.confirm) return
      const anyUni = uni as unknown as {
        openAppAuthorizeSetting?: (opt: Record<string, unknown>) => void
        openSetting?: (opt: Record<string, unknown>) => void
      }
      if (typeof anyUni.openAppAuthorizeSetting === 'function') {
        anyUni.openAppAuthorizeSetting({})
        return
      }
      if (typeof anyUni.openSetting === 'function') {
        anyUni.openSetting({})
      }
    },
  })
}
