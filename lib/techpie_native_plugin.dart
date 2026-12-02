import 'dart:convert';
import 'dart:ffi';
import 'dart:io';
import 'dart:isolate';

import 'package:ffi/ffi.dart';
import 'package:flutter/services.dart';

enum EcardLoginMethod { wechatOpenId, alipayOpenId }

enum EcardLoginError {
  invalidInput(1),
  authRejected(2),
  tls(4),
  network(5),
  timeout(6),
  protocol(7),
  unavailable(8),
  internal(9);

  const EcardLoginError(this.code);
  final int code;
}

final class EcardLoginException implements Exception {
  const EcardLoginException(this.error);
  final EcardLoginError error;
  @override
  String toString() => 'EcardLoginException(${error.name})';
}

final class EcardLoginResult {
  const EcardLoginResult({
    required this.cookie,
    required this.orgId,
    required this.idSerial,
    required this.cardId,
    this.name,
  });
  final String cookie;
  final String orgId;
  final String idSerial;
  final String cardId;
  final String? name;
}

typedef _LoginNative =
    Int32 Function(
      Pointer<Utf8>,
      Pointer<Utf8>,
      Pointer<Utf8>,
      Pointer<Pointer<Utf8>>,
    );
typedef _Login =
    int Function(
      Pointer<Utf8>,
      Pointer<Utf8>,
      Pointer<Utf8>,
      Pointer<Pointer<Utf8>>,
    );

/// Acquires a new JSESSIONID and binds the OpenID through the campus Home API.
/// Desktop callers pass their resolved proxy; mobile callers pass SYSTEM.
Future<EcardLoginResult> loginEcardViaOpenId({
  required String openId,
  required EcardLoginMethod method,
  required String proxy,
}) async {
  if ([openId, proxy].any((s) => s.contains('\x00'))) {
    throw const EcardLoginException(EcardLoginError.invalidInput);
  }
  var route = proxy;
  if (route == 'SYSTEM' && Platform.isAndroid) {
    try {
      final resolved = await const MethodChannel(
        'club.geekpie.ecard/network',
      ).invokeMethod<String>('systemProxy');
      if (resolved == null) {
        throw const EcardLoginException(EcardLoginError.network);
      }
      route = resolved;
    } on PlatformException {
      throw const EcardLoginException(EcardLoginError.network);
    }
  }
  return Isolate.run(() {
    final library = DynamicLibrary.open(
      Platform.isWindows
          ? 'techpie_ecard_auth.dll'
          : Platform.isIOS || Platform.isMacOS
          ? '@rpath/TechPieEcardAuth.framework/TechPieEcardAuth'
          : 'libtechpie_ecard_auth.so',
    );
    if (library.lookupFunction<Uint32 Function(), int Function()>(
          'tp_ecard_abi_version',
        )() !=
        2) {
      throw UnsupportedError('Incompatible eCard native library');
    }
    final login = library.lookupFunction<_LoginNative, _Login>(
      'tp_ecard_login_openid',
    );
    final release = library
        .lookupFunction<
          Void Function(Pointer<Utf8>),
          void Function(Pointer<Utf8>)
        >('tp_ecard_free');
    return using((arena) {
      final output = arena<Pointer<Utf8>>();
      final status = login(
        (method == EcardLoginMethod.alipayOpenId
                ? 'alipay_openid'
                : 'wechat_openid')
            .toNativeUtf8(allocator: arena),
        openId.toNativeUtf8(allocator: arena),
        route.toNativeUtf8(allocator: arena),
        output,
      );
      try {
        if (status != 0) {
          throw EcardLoginException(
            EcardLoginError.values.firstWhere(
              (error) => error.code == status,
              orElse: () => EcardLoginError.internal,
            ),
          );
        }
        if (output.value == nullptr) {
          throw const EcardLoginException(EcardLoginError.protocol);
        }
        final result =
            jsonDecode(output.value.toDartString()) as Map<String, dynamic>;
        final raw = result['raw'] as Map<String, dynamic>;
        return EcardLoginResult(
          cookie: result['token'] as String,
          orgId: raw['orgid'] as String,
          idSerial: result['sid'] as String,
          cardId: raw['cardid'] as String,
          name: result['name'] as String?,
        );
      } finally {
        release(output.value);
      }
    });
  });
}
