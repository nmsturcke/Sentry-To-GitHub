# type SentryStacktrace = {
#     frames?: Array<{
#         function?: string;
#         module?: string;
#         filename?: string;
#         abs_path?: string;
#         lineno?: number;
#         pre_context?: Array<string>;
#         context_line?: string;
#         post_context?: Array<string>;
#         in_app?: boolean;
#         vars?: Record<string, any>;
#         colno?: number;
#         data?: Record<string, any>;
#     }>;
# };
#
# type SentryEvent = {
#     event_id: string;
#     project: string;
#     release?: string;
#     dist?: string,
#     platform?: string;
#     message?: string,
#     datetime?: string;
#     tags?: Array<[string, string]>;
#     _metrics?: Record<string, number>;
#     _ref?: number;
#     _ref_version?: number;
#     contexts?: Record<string, any>;
#     culprit?: string;
#     environment?: string;
#     extra?: Record<string, any>;
#     fingerprint?: Array<string>;
#     grouping_config?: Record<string, any>;
#     hashes?: Array<string>;
#     level?: string;
#     location?: string;
#     logentry?: {
#         formatted?: string;
#         message?: string;
#         params?: Array<string>;
#     };
#     logger?: string;
#     metadata?: Record<string, any>;
#     modules?: Record<string, string>;
#     nodestore_insert?: number;
#     received?: number;
#     request?: {
#         url?: string;
#         method?: string;
#         headers?: Record<string, string>;
#         data?: string;
#         env?: Record<string, string>;
#         inferred_content_type?: string;
#         api_target?: string;
#         cookies?: Record<string, string>;
#     };
#     stacktrace?: SentryStacktrace;
#     timestamp?: number;
#     title?: string;
#     type?: string;
#     user?: {
#         id?: string;
#         email?: string;
#         ip_address?: string;
#         username?: string;
#         name?: string;
#         geo?: {
#             country_code?: string;
#             region?: string;
#             city?: string;
#         };
#     };
#     version?: string;
#     url?: string;
#     web_url?: string;
#     issue_url?: string;
#     issue_id?: string;
#     exception?: {
#         values: Array<{
#             type?: string;
#             value?: string;
#             module?: string;
#             mechanism?: {
#                 type?: string;
#                 handled?: boolean;
#                 data?: Record<string, any>;
#             };
#             stacktrace?: SentryStacktrace;
#         }>;
#     }
# };
#


def sentry_event_parser(event):
    """
    Parse a Sentry event and extract relevant information.

    :param event: The Sentry event to parse.
    :type event: dict
    :return: A dictionary containing parsed information.
    """

    parsed_event = {
        "event_id": event.get("event_id"),
        "project": event.get("project"),
        "release": event.get("release"),
        "dist": event.get("dist"),
        "platform": event.get("platform"),
        "message": event.get("message"),
        "datetime": event.get("datetime"),
        "tags": event.get("tags", []),
        "contexts": event.get("contexts", {}),
        "user": event.get("user", {}),
        "stacktrace": event.get("stacktrace", {}).get("frames", []),
        "exception": event.get("exception", {}).get("values", []),
    }

    return parsed_event
