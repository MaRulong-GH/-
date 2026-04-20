Place here for local Gradle compile (compileOnly):
- lib.5plus.base-release.aar
- uniapp-v8-release.aar
Copy from your HBuilderX installation: HBuilderX/plugins/uniapp-cli-v3/node_modules/@dcloudio/uni-app-plus/android/SDK/libs/

IntelliJ IDEA:
- Open the folder "Identification/dog-detector" (the parent that contains this file and settings.gradle), NOT only the "android" subfolder.
- Gradle: use Gradle Wrapper (8.7). Do not use a global Gradle 7.x with this project (AGP 8.4 requires Gradle 8.x).
- JDK: project uses Java 17 for compile (File > Settings > Build > Gradle > Gradle JVM).
