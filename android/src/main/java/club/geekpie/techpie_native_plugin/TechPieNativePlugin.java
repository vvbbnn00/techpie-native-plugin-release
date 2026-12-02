package club.geekpie.techpie_native_plugin;

import java.net.InetSocketAddress;
import java.net.Proxy;
import java.net.ProxySelector;
import java.net.URI;
import java.util.List;
import io.flutter.embedding.engine.plugins.FlutterPlugin;
import io.flutter.plugin.common.MethodCall;
import io.flutter.plugin.common.MethodChannel;

public final class TechPieNativePlugin implements FlutterPlugin, MethodChannel.MethodCallHandler {
    private MethodChannel channel;
    private static final URI CAMPUS = URI.create("https://ecard.shanghaitech.edu.cn/");

    @Override public void onAttachedToEngine(FlutterPluginBinding binding) {
        channel = new MethodChannel(binding.getBinaryMessenger(), "club.geekpie.ecard/network");
        channel.setMethodCallHandler(this);
    }

    @Override public void onDetachedFromEngine(FlutterPluginBinding binding) {
        channel.setMethodCallHandler(null);
        channel = null;
    }

    @Override public void onMethodCall(MethodCall call, MethodChannel.Result result) {
        if (!call.method.equals("systemProxy")) {
            result.notImplemented();
            return;
        }
        try {
            ProxySelector selector = ProxySelector.getDefault();
            List<Proxy> routes = selector == null ? null : selector.select(CAMPUS);
            if (routes == null || routes.isEmpty() || routes.get(0).type() == Proxy.Type.DIRECT) {
                result.success("DIRECT");
                return;
            }
            Proxy proxy = routes.get(0);
            if (proxy.type() == Proxy.Type.HTTP && proxy.address() instanceof InetSocketAddress) {
                InetSocketAddress address = (InetSocketAddress) proxy.address();
                String host = address.getHostString();
                if (host.indexOf(':') >= 0 && !host.startsWith("[")) host = "[" + host + "]";
                result.success("PROXY " + host + ":" + address.getPort());
                return;
            }
        } catch (RuntimeException ignored) { }
        result.error("ECARD_PROXY", "The configured proxy could not be resolved", null);
    }
}
