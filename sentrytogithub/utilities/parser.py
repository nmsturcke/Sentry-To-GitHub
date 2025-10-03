import json
import os
import time

from app.config import Config
from utilities.common import new_logger

DEBUG_SAVE_EVENTS_TO = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "saved_events"
)
logger = new_logger(__name__)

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


def save_event(event: dict, parsed_event: dict):
    """
    This is only a debugging function to save the events passing through.

    This will not work in production. Additionally, it is likely it's removed when development is complete.

    :param event: The original event received by the application.
    :type event: dict
    :param parsed_event: The parsed event
    :type parsed_event: dict
    """

    if not os.path.exists(DEBUG_SAVE_EVENTS_TO):
        os.makedirs(DEBUG_SAVE_EVENTS_TO, mode=0o755)

    event_path = os.path.join(
        DEBUG_SAVE_EVENTS_TO, f"event_{event.get('event_id', str(time.time()))}.json"
    )

    with open(event_path, "w") as f:
        json.dump(
            {"now": time.time(), "original": event, "parsed": parsed_event}, f, indent=4
        )
        logger.debug(f"Saved event to event_{event.get('event_id', 'unknown')}.json")


def sentry_event_parser(event: dict, database_entry: dict):
    """
    Parse a Sentry event and extract relevant information.

    :param event: The Sentry event to parse.
    :type event: dict
    :return: A dictionary containing parsed information.
    """

    event = event.get("data", event).get("event", event)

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

    logger.info(
        f"Parsed Sentry event {event.get('event_id', 'unknown')} for project {event.get('project', 'unknown')}"
    )

    if Config.ENVIRONMENT == "development":
        save_event(event, parsed_event)

    new_line = "\n"
    description = ""

    if event.get("message"):
        description += f"Error [{event['message']}]({event.get('web_url', 'https://sentry-to-github.nickyux.com')})"
    if event.get("culprit"):
        description += f" caused by `{event['culprit']}`"
    if event.get("tags"):
        description += f"\n\nTags: \n> {(new_line + '> ').join(f'{k}: {v}' for k, v in event['tags'])}\n"
    if event.get("web_url") and not event.get("message"):
        description += f"\n\n> Sentry Issue: {event['web_url']}"

    issue_labels = database_entry.get("labels", [])

    return {
        "title": event.get("title", "Sentry Issue"),
        "description": description,
        "labels": ["sentry-to-github"] + issue_labels,
        "assignees": database_entry.get("assignees", []),
    }
