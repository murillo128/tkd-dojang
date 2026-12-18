package es.sergio.dojang3dan;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.util.JsonReader;
import android.util.JsonToken;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.webkit.WebChromeClient;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.window.OnBackInvokedDispatcher;
import android.window.OnBackInvokedCallback;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.StringReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/** Offline-only container. All content is packaged in assets/ and no permissions are requested. */
public final class MainActivity extends Activity {
    private static final String HOST = "appassets.androidplatform.net";
    private static final String START = "https://" + HOST + "/index.html";
    private static final int MAX_REVIEW_JSON_BYTES = 2 * 1024 * 1024;
    private WebView webView;
    private ClipboardManager clipboard;
    private volatile boolean activityResumed;
    private volatile boolean localPageReady;
    private boolean mainFrameFailed;

    @Override public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().setStatusBarColor(Color.rgb(16, 28, 40));
        getWindow().setNavigationBarColor(Color.rgb(16, 28, 40));
        if (Build.VERSION.SDK_INT >= 29) {
            getWindow().setStatusBarContrastEnforced(false);
            getWindow().setNavigationBarContrastEnforced(false);
        }
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
        } else {
            getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        }

        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(Color.rgb(16, 28, 40));
        root.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
          @Override public WindowInsets onApplyWindowInsets(View view, WindowInsets insets) {
            if (Build.VERSION.SDK_INT >= 30) {
                android.graphics.Insets bars = insets.getInsets(
                    WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout()
                    | WindowInsets.Type.ime());
                view.setPadding(bars.left, bars.top, bars.right, bars.bottom);
            } else {
                view.setPadding(insets.getSystemWindowInsetLeft(), insets.getSystemWindowInsetTop(),
                    insets.getSystemWindowInsetRight(), insets.getSystemWindowInsetBottom());
            }
            return insets;
          }
        });
        webView = new WebView(this);
        clipboard = (ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
        webView.setBackgroundColor(Color.rgb(16, 28, 40));
        WebView.setWebContentsDebuggingEnabled(false);
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(false);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setAllowFileAccessFromFileURLs(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        settings.setSupportMultipleWindows(false);
        settings.setBuiltInZoomControls(false);
        settings.setDisplayZoomControls(false);
        settings.setMediaPlaybackRequiresUserGesture(true);
        settings.setCacheMode(WebSettings.LOAD_DEFAULT);
        settings.setTextZoom(100);
        webView.addJavascriptInterface(new ReviewClipboardBridge(), "DojangAndroid");
        webView.setWebChromeClient(new WebChromeClient());
        webView.setWebViewClient(new WebViewClient() {
            @Override public void onPageStarted(WebView view, String url, Bitmap favicon) {
                localPageReady = false;
                mainFrameFailed = false;
            }

            @Override public void onPageFinished(WebView view, String url) {
                Uri uri = Uri.parse(url);
                String path = uri.getPath();
                localPageReady = !mainFrameFailed && isLocal(uri)
                    && ("/index.html".equals(path) || "/".equals(path));
            }

            @Override public void onReceivedError(WebView view, WebResourceRequest request,
                    WebResourceError error) {
                if (request.isForMainFrame()) {
                    mainFrameFailed = true;
                    localPageReady = false;
                }
            }

            @Override public void onReceivedHttpError(WebView view, WebResourceRequest request,
                    WebResourceResponse error) {
                if (request.isForMainFrame()) {
                    mainFrameFailed = true;
                    localPageReady = false;
                }
            }

            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if (!isLocal(uri)) return response(403, "Forbidden", "Acceso no disponible.");
                if (!"GET".equals(request.getMethod())) return response(405, "Method Not Allowed", "");
                String path = uri.getPath();
                if (path == null || path.equals("/")) path = "/index.html";
                if (path.contains("..") || path.indexOf('\\') >= 0 || path.indexOf('\0') >= 0) {
                    return response(403, "Forbidden", "");
                }
                try {
                    InputStream stream = getAssets().open(path.substring(1));
                    String mime = mimeType(path);
                    Map<String, String> headers = new HashMap<>();
                    headers.put("X-Content-Type-Options", "nosniff");
                    headers.put("Cache-Control", "no-cache");
                    if ("text/html".equals(mime)) {
                        // JavaScript interfaces are visible to every frame. This app has none.
                        headers.put("Content-Security-Policy", "frame-src 'none'; object-src 'none'; "
                            + "base-uri 'none'; form-action 'none'");
                    }
                    return new WebResourceResponse(mime, isText(mime) ? "UTF-8" : null,
                        200, "OK", headers, stream);
                } catch (IOException missing) {
                    return response(404, "Not Found", "Recurso no encontrado.");
                }
            }

            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if (isLocal(uri)) return false;
                if (request.isForMainFrame() && request.hasGesture() && "https".equals(uri.getScheme())) {
                    try {
                        startActivity(new Intent(Intent.ACTION_VIEW, uri).addCategory(Intent.CATEGORY_BROWSABLE));
                    } catch (ActivityNotFoundException noBrowser) { /* Remain in the offline app. */ }
                }
                return true;
            }
        });
        root.addView(webView, new FrameLayout.LayoutParams(
            FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT));
        setContentView(root);
        root.requestApplyInsets();
        webView.loadUrl(START);

        if (Build.VERSION.SDK_INT >= 33) {
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                OnBackInvokedDispatcher.PRIORITY_DEFAULT, new OnBackInvokedCallback() {
                    @Override public void onBackInvoked() { handleBack(); }
                });
        }
    }

    private static boolean isLocal(Uri uri) {
        return "https".equals(uri.getScheme()) && HOST.equals(uri.getHost()) && uri.getPort() == -1;
    }

    /** A write-only, bounded bridge for exporting the user's review of the packaged techniques. */
    public final class ReviewClipboardBridge {
        @JavascriptInterface public boolean copyReviewJson(String text) {
            if (!activityResumed || !localPageReady || clipboard == null || !validReviewJson(text)) {
                return false;
            }
            try {
                // WebView bridge calls are synchronous on its worker thread. Waiting for the UI
                // thread here can deadlock; ClipboardManager talks directly to the system service.
                clipboard.setPrimaryClip(ClipData.newPlainText("Revisión Dojang 3 Dan", text));
                return true;
            } catch (RuntimeException unavailable) {
                // Includes system policy, service failure and Binder transaction size limits.
                return false;
            }
        }
    }

    private static boolean validReviewJson(String text) {
        if (text == null || text.length() == 0 || text.length() > MAX_REVIEW_JSON_BYTES
                || text.indexOf('\0') >= 0
                || text.getBytes(StandardCharsets.UTF_8).length > MAX_REVIEW_JSON_BYTES) {
            return false;
        }
        // Stream strict JSON without constructing a second copy of the complete report.
        // Limit nesting before the reader grows its stack; quoted brackets remain ordinary text.
        try (JsonReader reader = new JsonReader(new StringReader(text))) {
            reader.setLenient(false);
            JsonToken first = reader.peek();
            if (first != JsonToken.BEGIN_OBJECT && first != JsonToken.BEGIN_ARRAY) return false;
            int depth = 0;
            while (true) {
                switch (reader.peek()) {
                    case BEGIN_OBJECT:
                        if (++depth > 64) return false;
                        reader.beginObject();
                        break;
                    case BEGIN_ARRAY:
                        if (++depth > 64) return false;
                        reader.beginArray();
                        break;
                    case END_OBJECT:
                        reader.endObject();
                        depth--;
                        break;
                    case END_ARRAY:
                        reader.endArray();
                        depth--;
                        break;
                    case NAME:
                        reader.nextName();
                        break;
                    case STRING:
                    case NUMBER:
                        reader.nextString();
                        break;
                    case BOOLEAN:
                        reader.nextBoolean();
                        break;
                    case NULL:
                        reader.nextNull();
                        break;
                    case END_DOCUMENT:
                        return depth == 0;
                    default:
                        return false;
                }
            }
        } catch (IOException | RuntimeException malformed) {
            return false;
        }
    }

    private WebResourceResponse response(int status, String reason, String text) {
        return new WebResourceResponse("text/plain", "UTF-8", status, reason, null,
            new ByteArrayInputStream(text.getBytes(java.nio.charset.StandardCharsets.UTF_8)));
    }

    private static boolean isText(String mime) {
        return mime.startsWith("text/") || mime.contains("javascript") || mime.contains("json") || mime.contains("svg");
    }

    private static String mimeType(String path) {
        String p = path.toLowerCase(Locale.ROOT);
        if (p.endsWith(".html")) return "text/html";
        if (p.endsWith(".css")) return "text/css";
        if (p.endsWith(".js") || p.endsWith(".mjs")) return "application/javascript";
        if (p.endsWith(".json") || p.endsWith(".webmanifest")) return "application/json";
        if (p.endsWith(".svg")) return "image/svg+xml";
        if (p.endsWith(".png")) return "image/png";
        if (p.endsWith(".jpg") || p.endsWith(".jpeg")) return "image/jpeg";
        if (p.endsWith(".webp")) return "image/webp";
        if (p.endsWith(".gif")) return "image/gif";
        if (p.endsWith(".woff2")) return "font/woff2";
        if (p.endsWith(".woff")) return "font/woff";
        if (p.endsWith(".ttf")) return "font/ttf";
        if (p.endsWith(".pdf")) return "application/pdf";
        if (p.endsWith(".ico")) return "image/x-icon";
        return "application/octet-stream";
    }

    private void emit(String eventName) {
        if (webView != null) webView.evaluateJavascript(
            "window.dispatchEvent(new Event('" + eventName + "'));", null);
    }

    @Override protected void onPause() {
        activityResumed = false;
        emit("tkd:pause");
        if (webView != null) webView.onPause();
        super.onPause();
    }

    @Override protected void onResume() {
        super.onResume();
        activityResumed = true;
        if (webView != null) webView.onResume();
        emit("tkd:resume");
    }

    private void handleBack() {
        if (webView == null) { finish(); return; }
        webView.evaluateJavascript(
            "(function(){return typeof window.TKDNativeBack==='function' && window.TKDNativeBack()===true;})()",
            new ValueCallback<String>() {
              @Override public void onReceiveValue(String handled) {
                if (!"true".equals(handled)) {
                    if (webView == null) return;
                    if (webView.canGoBack()) webView.goBack();
                    else finish();
                }
              }
            });
    }

    @Override public void onBackPressed() { handleBack(); }

    @Override protected void onDestroy() {
        activityResumed = false;
        localPageReady = false;
        if (webView != null) {
            webView.removeJavascriptInterface("DojangAndroid");
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }
}
