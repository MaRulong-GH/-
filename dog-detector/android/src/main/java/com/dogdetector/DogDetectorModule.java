package com.dogdetector;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.util.Base64;
import android.util.Log;

import com.alibaba.fastjson.JSONArray;
import com.alibaba.fastjson.JSONObject;

import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;

import ai.onnxruntime.OnnxTensor;
import ai.onnxruntime.OnnxValue;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtSession;
import io.dcloud.feature.uniapp.annotation.UniJSMethod;
import io.dcloud.feature.uniapp.bridge.UniJSCallback;
import io.dcloud.feature.uniapp.common.UniModule;

/**
 * YOLOv8n ONNX 推理（输入名 images，1x3x416x416），检测 COCO 猫(15)/狗(16)。
 * 逻辑与历史 release 字节码一致，便于在仓库中维护与重新打 AAR。
 */
public class DogDetectorModule extends UniModule {

    private static final String TAG = "DogDetector";
    private static final int INPUT_SIZE = 416;
    private static final int DOG_CLASS_ID = 16;
    private static final int CAT_CLASS_ID = 15;
    private static final float CONF_THRESHOLD = 0.35f;
    private static final float IOU_THRESHOLD = 0.45f;

    private OrtEnvironment env;
    private OrtSession session;
    private boolean ready;

    private static final class Detection {
        final int classId;
        final float confidence;
        final float x;
        final float y;
        final float w;
        final float h;

        Detection(int classId, float confidence, float x, float y, float w, float h) {
            this.classId = classId;
            this.confidence = confidence;
            this.x = x;
            this.y = y;
            this.w = w;
            this.h = h;
        }
    }

    @UniJSMethod(uiThread = false)
    public void init(JSONObject options, UniJSCallback callback) {
        try {
            if (ready && session != null) {
                callOk(callback, "already initialized");
                return;
            }
            Context ctx = mUniSDKInstance.getContext();
            String modelPath = ensureModelFile(ctx, "yolov8n.onnx");
            env = OrtEnvironment.getEnvironment();
            OrtSession.SessionOptions opts = new OrtSession.SessionOptions();
            opts.setIntraOpNumThreads(2);
            session = env.createSession(modelPath, opts);
            ready = true;
            Log.i(TAG, "ONNX session created: " + modelPath);
            callOk(callback, "init success");
        } catch (Exception e) {
            Log.e(TAG, "init failed", e);
            callError(callback, e.getMessage());
        }
    }

    @UniJSMethod(uiThread = false)
    public void detect(JSONObject options, UniJSCallback callback) {
        try {
            if (!ready || session == null) {
                callError(callback, "detector not initialized, call init() first");
                return;
            }
            Bitmap bmp = decodeBitmap(options);
            if (bmp == null) {
                callError(callback, "cannot decode image");
                return;
            }
            int origW = bmp.getWidth();
            int origH = bmp.getHeight();
            Bitmap resized = Bitmap.createScaledBitmap(bmp, INPUT_SIZE, INPUT_SIZE, true);
            if (resized != bmp) {
                bmp.recycle();
            }
            float[] inputData = bitmapToFloatArray(resized);
            resized.recycle();

            long[] shape = new long[]{1, 3, INPUT_SIZE, INPUT_SIZE};
            try (OnnxTensor tensor = OnnxTensor.createTensor(env, java.nio.FloatBuffer.wrap(inputData), shape);
                 OrtSession.Result result = session.run(Collections.singletonMap("images", tensor))) {
                OnnxValue outVal = result.get(0);
                Object raw = outVal.getValue();
                if (!(raw instanceof float[][][])) {
                    callError(callback, "unexpected output type");
                    return;
                }
                float[][][] out3 = (float[][][]) raw;
                float[][] preds = out3[0];
                List<Detection> detections = postProcess(preds, origW, origH);

                boolean hasDog = false;
                boolean hasCat = false;
                JSONArray boxes = new JSONArray();
                for (Detection d : detections) {
                    if (d.classId == DOG_CLASS_ID) {
                        hasDog = true;
                    }
                    if (d.classId == CAT_CLASS_ID) {
                        hasCat = true;
                    }
                    JSONObject box = new JSONObject();
                    box.put("classId", d.classId);
                    box.put("confidence", Math.round(d.confidence * 1000f) / 1000.0);
                    box.put("x", d.x);
                    box.put("y", d.y);
                    box.put("width", d.w);
                    box.put("height", d.h);
                    boxes.add(box);
                }
                JSONObject data = new JSONObject();
                data.put("hasDog", hasDog);
                data.put("hasCat", hasCat);
                data.put("hasPet", hasDog || hasCat);
                data.put("boxes", boxes);
                data.put("count", boxes.size());
                callOk(callback, data);
            }
        } catch (Exception e) {
            Log.e(TAG, "detect failed", e);
            callError(callback, e.getMessage());
        }
    }

    @UniJSMethod(uiThread = false)
    public void release(JSONObject options, UniJSCallback callback) {
        try {
            if (session != null) {
                session.close();
                session = null;
            }
            ready = false;
            callOk(callback, "released");
        } catch (Exception e) {
            callError(callback, e.getMessage());
        }
    }

    private Bitmap decodeBitmap(JSONObject opts) {
        String b64 = opts.getString("base64");
        if (b64 != null && !b64.isEmpty()) {
            if (b64.contains(",")) {
                b64 = b64.substring(b64.indexOf(',') + 1);
            }
            byte[] bytes = Base64.decode(b64, Base64.DEFAULT);
            return BitmapFactory.decodeByteArray(bytes, 0, bytes.length);
        }
        String path = opts.getString("filePath");
        if (path != null && !path.isEmpty()) {
            path = path.replace("file://", "");
            return BitmapFactory.decodeFile(path);
        }
        return null;
    }

    /** NCHW 1x3xHxW，RGB，0~1，行主序与历史实现一致 */
    private float[] bitmapToFloatArray(Bitmap bitmap) {
        int w = bitmap.getWidth();
        int h = bitmap.getHeight();
        int[] px = new int[w * h];
        bitmap.getPixels(px, 0, w, 0, 0, w, h);
        int n = w * h;
        float[] out = new float[3 * n];
        for (int i = 0; i < n; i++) {
            int c = px[i];
            int r = (c >> 16) & 0xff;
            int g = (c >> 8) & 0xff;
            int b = c & 0xff;
            out[i] = r / 255.0f;
            out[i + n] = g / 255.0f;
            out[i + 2 * n] = b / 255.0f;
        }
        return out;
    }

    /**
     * preds 形状 [84][numPred]，行 0~3 为 cx,cy,w,h（416 尺度），行 4~83 为各类分数。
     */
    private List<Detection> postProcess(float[][] preds, int origW, int origH) {
        int numPred = preds[0].length;
        List<Detection> list = new ArrayList<>();
        for (int i = 0; i < numPred; i++) {
            float cx = preds[0][i];
            float cy = preds[1][i];
            float bw = preds[2][i];
            float bh = preds[3][i];
            int bestClass = -1;
            float bestScore = 0f;
            for (int c = 0; c < 80; c++) {
                float s = preds[4 + c][i];
                if (s > bestScore) {
                    bestScore = s;
                    bestClass = c;
                }
            }
            if (bestScore < CONF_THRESHOLD) {
                continue;
            }
            if (bestClass != DOG_CLASS_ID && bestClass != CAT_CLASS_ID) {
                continue;
            }
            float x1 = (cx - bw / 2f) / INPUT_SIZE * origW;
            float y1 = (cy - bh / 2f) / INPUT_SIZE * origH;
            float w = bw / INPUT_SIZE * origW;
            float h = bh / INPUT_SIZE * origH;
            list.add(new Detection(bestClass, bestScore, x1, y1, w, h));
        }
        return nms(list, IOU_THRESHOLD);
    }

    private List<Detection> nms(List<Detection> dets, float iouThresh) {
        dets.sort(Comparator.comparingDouble((Detection a) -> a.confidence).reversed());
        boolean[] suppressed = new boolean[dets.size()];
        List<Detection> out = new ArrayList<>();
        for (int i = 0; i < dets.size(); i++) {
            if (suppressed[i]) {
                continue;
            }
            out.add(dets.get(i));
            for (int j = i + 1; j < dets.size(); j++) {
                if (suppressed[j]) {
                    continue;
                }
                if (iou(dets.get(i), dets.get(j)) > iouThresh) {
                    suppressed[j] = true;
                }
            }
        }
        return out;
    }

    private float iou(Detection a, Detection b) {
        float ax2 = a.x + a.w;
        float ay2 = a.y + a.h;
        float bx2 = b.x + b.w;
        float by2 = b.y + b.h;
        float ix1 = Math.max(a.x, b.x);
        float iy1 = Math.max(a.y, b.y);
        float ix2 = Math.min(ax2, bx2);
        float iy2 = Math.min(ay2, by2);
        float inter = Math.max(0f, ix2 - ix1) * Math.max(0f, iy2 - iy1);
        float uni = a.w * a.h + b.w * b.h - inter;
        return uni <= 0f ? 0f : inter / uni;
    }

    private String ensureModelFile(Context ctx, String assetName) throws Exception {
        File out = new File(ctx.getFilesDir(), assetName);
        if (out.exists() && out.length() > 0) {
            return out.getAbsolutePath();
        }
        try (InputStream is = ctx.getAssets().open(assetName);
             FileOutputStream fos = new FileOutputStream(out)) {
            byte[] buf = new byte[8192];
            int n;
            while ((n = is.read(buf)) > 0) {
                fos.write(buf, 0, n);
            }
        }
        return out.getAbsolutePath();
    }

    private void callOk(UniJSCallback cb, Object data) {
        if (cb == null) {
            return;
        }
        JSONObject o = new JSONObject();
        o.put("code", 0);
        o.put("data", data);
        cb.invoke(o);
    }

    private void callError(UniJSCallback cb, String msg) {
        if (cb == null) {
            return;
        }
        JSONObject o = new JSONObject();
        o.put("code", -1);
        o.put("message", msg != null ? msg : "unknown error");
        cb.invoke(o);
    }
}
