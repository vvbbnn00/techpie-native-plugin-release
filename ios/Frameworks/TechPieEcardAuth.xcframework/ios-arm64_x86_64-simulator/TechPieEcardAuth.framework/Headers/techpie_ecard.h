#ifndef TECHPIE_ECARD_H
#define TECHPIE_ECARD_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
#if defined(_WIN32)
# if defined(TECHPIE_ECARD_BUILD)
#  define TP_ECARD_API __declspec(dllexport)
# else
#  define TP_ECARD_API __declspec(dllimport)
# endif
#else
# define TP_ECARD_API __attribute__((visibility("default")))
#endif

enum tp_ecard_status {
    TP_ECARD_OK = 0,
    TP_ECARD_INVALID_INPUT = 1,
    TP_ECARD_AUTH_REJECTED = 2,
    TP_ECARD_TLS = 4,
    TP_ECARD_NETWORK = 5,
    TP_ECARD_TIMEOUT = 6,
    TP_ECARD_PROTOCOL = 7,
    TP_ECARD_UNAVAILABLE = 8,
    TP_ECARD_INTERNAL = 9
};

TP_ECARD_API uint32_t tp_ecard_abi_version(void);

/* Strings are NUL-terminated UTF-8 and borrowed for this call. method is
 * "wechat_openid" or "alipay_openid"; proxy is "DIRECT", "SYSTEM", or
 * "PROXY host:port". A single 20-second deadline covers the whole login.
 * On success, *result_json contains {sid, name?, token, raw: {cookies,
 * orgid, idserial, cardid}}. On failure it is NULL. Release a successful
 * result with tp_ecard_free. Run this synchronous call on a worker thread. */
TP_ECARD_API int32_t tp_ecard_login_openid(
    const char *method, const char *openid, const char *proxy, char **result_json);
TP_ECARD_API void tp_ecard_free(char *result_json);
#ifdef __cplusplus
}
#endif
#endif
