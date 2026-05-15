# Uni-app / 自定义基座集成 dog-detector 时的 ONNX 依赖说明

## 现象

Logcat：

```text
Caused by: java.lang.ClassNotFoundException: ai.onnxruntime.OrtEnvironment
```

## 原因

`dog-detector-release.aar` 由 Android Library 打出时，**只会包含本模块编译产物**，不会把 Maven 里的 `onnxruntime-android`（Java API + `.so`）自动打进这一个 AAR。

Uni-app 把 **`nativeplugins/dog-detector/android/dog-detector-release.aar`** 打进 APK 时，若工程里**没有**再引入 ONNX Runtime，运行时就会缺 `ai.onnxruntime.*`。

## 做法（任选其一）

### A. 双 AAR（推荐，不必改 Gradle 插件）

1. 下载官方 AAR（与 `build.gradle` 中版本一致，当前为 **1.17.3**）：  
   https://repo1.maven.org/maven2/com/microsoft/onnxruntime/onnxruntime-android/1.17.3/onnxruntime-android-1.17.3.aar  

2. 将 **`onnxruntime-android-1.17.3.aar`** 放到 **`app/nativeplugins/dog-detector/android/`**，与 **`dog-detector-release.aar` 同一目录**。  

3. 重新打**自定义调试基座**或云打包，再安装测试。

可用仓库内脚本自动下载并复制（见上级目录 `scripts/stage-onnx-for-uniapp.ps1`）。

### B. 宿主 App 若可自行写 Gradle

在主工程 `dependencies` 中增加：

```gradle
implementation 'com.microsoft.onnxruntime:onnxruntime-android:1.17.3'
```

（Uni-app 若无可改原生 Gradle，则用做法 A。）

## 重新生成 `dog-detector-release.aar`

**说明**：用 Gradle 打 Android AAR **必须**能访问 Android SDK（`compileSdk` 等）；无法做到「完全无 SDK」的本地编译。若不想在本机配置 SDK，可用仓库 **GitHub Actions**：`.github/workflows/build-dog-detector-aar.yml` → 手动运行 workflow → 下载产物 **`dog-detector-release`** 中的 AAR，放到 **`app/nativeplugins/dog-detector/android/`**。

### 本机构建（需本机有 SDK）

1. 任选其一：在 **`Identification/dog-detector/`** 根目录新建 **`local.properties`**（勿提交 Git），例如  
   `sdk.dir=C\:\\Users\\你的用户名\\AppData\\Local\\Android\\Sdk`；或设置环境变量 **`ANDROID_HOME`** / **`ANDROID_SDK_ROOT`** 指向同一 SDK（可不写 `local.properties`）。

2. 在 **`dog-detector`** 目录执行：  
   `gradlew.bat :android:copyReleaseAarToUniapp`  
   会先执行 **`assembleRelease`**，再把 **`android/build/outputs/aar/android-release.aar`** 复制为 **`app/nativeplugins/dog-detector/android/dog-detector-release.aar`**。

3. 若只打 AAR、不自动拷贝：  
   `gradlew.bat :android:assembleRelease`  
   产物路径同上，可自行重命名并拷到 Uni-app 插件目录。

## 版本对应

须与 `dog-detector/android/build.gradle` 中一致：

```gradle
implementation 'com.microsoft.onnxruntime:onnxruntime-android:1.17.3'
```

## PetCameraModule（原生预览 + 变焦，与 dog-detector 同 AAR）

- 源码：`android/src/main/java/com/dogdetector/PetCameraModule.java`（当前为占位 `ping` / `startPreview` / `setZoom` 等）。
- Uni 注册：`app/nativeplugins/dog-detector/package.json` 的 `plugins` 数组中已增加 `name: "pet-camera-kit"`；JS 使用 `uni.requireNativePlugin('pet-camera-kit')`。
- JS 封装：`app/nativeplugins/dog-detector/js/pet-camera-kit.js`。
- 重新打 **`dog-detector-release.aar`** 并覆盖 `app/nativeplugins/dog-detector/android/` 后，再打自定义基座/云打包。
- 后续在 `PetCameraModule` 内接入 **CameraX**（预览、`setZoomRatio`、`ImageAnalysis` 取帧），并在 `dog/camera.vue` / `cat/camera.vue` 用该模块替换 Web `getUserMedia` 路径，与现有 `dogDetector.detect` 串联。
