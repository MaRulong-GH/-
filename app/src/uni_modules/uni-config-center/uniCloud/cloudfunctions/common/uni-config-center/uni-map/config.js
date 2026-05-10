module.exports = {
	// 默认使用腾讯地图服务端能力。客户端 App 地图 SDK Key 仍配置在 manifest.json。
	default: 'qqmap',
	key: {
		// 腾讯位置服务 WebServiceAPI 类型 Key，用于 uni-map-co 的地点搜索、关键词提示、逆地址解析。
		qqmap: 'DKVBZ-LAML7-ONBXX-H2Q2A-AVYI5-BZFIL',
		// 如后续切换高德服务端能力，在这里配置高德 Web 服务 Key。
		amap: ''
	}
}
