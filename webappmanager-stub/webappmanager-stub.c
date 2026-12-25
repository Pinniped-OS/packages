/*
 * webappmanager-stub: answers on com.palm.webappmanager when the webOS web
 * app manager (WebAppMgr) is not installed.
 *
 * LuneOS's boot manager stays in its "startup" state until this name is on
 * the bus, and the card shell has no gestures or system menu until the boot
 * manager leaves that state. This program registers the name and tells
 * callers that no web app is running and none can be launched.
 *
 * SPDX-License-Identifier: MIT
 */

#include <glib.h>
#include <glib-unix.h>
#include <luna-service2/lunaservice.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

#define SERVICE_NAME "com.palm.webappmanager"

#define NO_WEB_APPS \
    "{\"returnValue\":false,\"errorCode\":-1," \
    "\"errorText\":\"No web app manager is installed; web apps cannot run\"}"

static void reply(LSHandle *handle, LSMessage *message, const char *payload)
{
    LSError error;

    LSErrorInit(&error);
    if (!LSMessageReply(handle, message, payload, &error)) {
        LSErrorPrint(&error, stderr);
        LSErrorFree(&error);
    }
}

/* LunaAppManager reads "apps": [{"appId": ..., "processId": ...}]. */
static bool list_running_apps(LSHandle *handle, LSMessage *message, void *data)
{
    (void)data;
    reply(handle, message, "{\"returnValue\":true,\"apps\":[],\"running\":[]}");
    return true;
}

static bool nothing_to_do(LSHandle *handle, LSMessage *message, void *data)
{
    (void)data;
    reply(handle, message, "{\"returnValue\":true}");
    return true;
}

static bool no_web_apps(LSHandle *handle, LSMessage *message, void *data)
{
    (void)data;
    g_message("%s: refused, no web app manager is installed",
              LSMessageGetMethod(message));
    reply(handle, message, NO_WEB_APPS);
    return true;
}

static LSMethod methods[] = {
    { "listRunningApps", list_running_apps, 0 },
    { "closeAllApps", nothing_to_do, 0 },
    { "launchApp", no_web_apps, 0 },
    { "launchUrl", no_web_apps, 0 },
    { "relaunch", no_web_apps, 0 },
    { "killApp", no_web_apps, 0 },
    { "closeByProcessId", no_web_apps, 0 },
    { "pauseApp", no_web_apps, 0 },
    { 0, 0, 0 },
};

static gboolean quit(gpointer loop)
{
    g_main_loop_quit(loop);
    return G_SOURCE_REMOVE;
}

int main(void)
{
    GMainLoop *loop = g_main_loop_new(NULL, FALSE);
    LSHandle *handle = NULL;
    LSError error;

    LSErrorInit(&error);
    if (!LSRegister(SERVICE_NAME, &handle, &error) ||
        !LSRegisterCategory(handle, "/", methods, NULL, NULL, &error) ||
        !LSGmainAttach(handle, loop, &error)) {
        LSErrorPrint(&error, stderr);
        LSErrorFree(&error);
        return EXIT_FAILURE;
    }

    g_unix_signal_add(SIGTERM, quit, loop);
    g_unix_signal_add(SIGINT, quit, loop);
    g_message("registered %s; web apps are not available", SERVICE_NAME);
    g_main_loop_run(loop);

    if (!LSUnregister(handle, &error)) {
        LSErrorPrint(&error, stderr);
        LSErrorFree(&error);
    }
    g_main_loop_unref(loop);
    return EXIT_SUCCESS;
}
