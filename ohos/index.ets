import { FlutterPlugin, FlutterPluginBinding } from '@ohos/flutter_ohos';

export default class TechPieNativePlugin implements FlutterPlugin {
  getUniqueClassName(): string { return 'TechPieNativePlugin'; }
  onAttachedToEngine(binding: FlutterPluginBinding): void {}
  onDetachedFromEngine(binding: FlutterPluginBinding): void {}
}
