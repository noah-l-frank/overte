//
//  WindowRoot.qml
//
//  Created by Anthony Thibault on 14 Feb 2017
//  Copyright 2017 High Fidelity, Inc.
//
//  Distributed under the Apache License, Version 2.0.
//  See the accompanying file LICENSE or http://www.apache.org/licenses/LICENSE-2.0.html
//
//  This qml is used when tablet content is shown on the 2d overlay ui
//  TODO: FIXME: this is practically identical to TabletRoot.qml

import "../../windows" as Windows
import QtQuick 2.0
import QtQuick.Window 2.2 as NativeWindow
import Hifi 1.0
import TabletScriptingInterface 1.0

import Qt.labs.settings 1.0
import controlsUit 1.0 as HifiControls

Windows.ScrollingWindow {
    id: tabletRoot
    objectName: "tabletRoot"
    property string username: typeof Account !== "undefined" && Account ? Account.username : "Unknown user"
    readonly property string usernameShort: username.substring(0, 14) + (username.length > 14 ? "..." : "")
    readonly property string semanticScreenId: {
        if (!loader.item) { return "" }
        return loader.item.hasOwnProperty("semanticScreenId")
            ? loader.item.semanticScreenId : loader.item.objectName || ""
    }
    signal screenChanged(var type, var url);

    property var pageSurface: QmlSurface
    property var rootMenu;
    property string subMenu: ""
    property var tabletProxy: Tablet.getTablet("com.highfidelity.interface.tablet.system")
    property var semanticSourceHistory: []
    property var _inlineSource: null
    property var _webLoadTicket: null

    Component.onDestruction: _retireInlineSource()

    function _retireInlineSource() {
        _webLoadTicket = {};
        if (_inlineSource) { _inlineSource.retire(); }
        _inlineSource = null;
    }

    function _releaseScreenSpaceInput() {
        if (!screenSpaceMode) { return; }
        // Qt 5's Android hideInputPanel only closes the keyboard. Moving
        // focus out of the old editor also resets its native selection handles
        // and edit toolbar before the tablet page is hidden or destroyed.
        tabletRoot.forceActiveFocus(Qt.OtherFocusReason);
        Qt.inputMethod.reset();
        Qt.inputMethod.hide();
    }
    property string semanticBackTarget: ""
    HifiControls.TouchUiProfile { id: touchUiProfile; objectName: "tabletTouchProfile" }
    property bool screenSpaceMode: false
    property real screenSpaceContentScale: touchUiProfile.screenSpaceContentScale
    property bool screenSpaceCenterHorizontally: touchUiProfile.centerScreenSpaceHorizontally
    property int screenSpaceSafeInsetLeft: touchUiProfile.safeInsetLeft
    property int screenSpaceSafeInsetTop: touchUiProfile.safeInsetTop
    property int screenSpaceSafeInsetRight: touchUiProfile.safeInsetRight
    property int screenSpaceSafeInsetBottom: touchUiProfile.safeInsetBottom
    property int screenSpaceImeInsetBottom: touchUiProfile.imeInsetBottom
    property bool screenSpaceKeyboardVisible: touchUiProfile.keyboardVisible
    readonly property var inputWindow: tabletRoot.NativeWindow.Window.window
    property int screenSpaceSurfaceWidth: touchUiProfile.surfaceWidth
    property int screenSpaceSurfaceHeight: touchUiProfile.surfaceHeight
    property real screenSpaceDensity: touchUiProfile.density
    property real screenSpaceFontScale: touchUiProfile.fontScale

    shown: false
    resizable: false
    closable: !screenSpaceMode
    pinnable: !screenSpaceMode
    alwaysOnTop: screenSpaceMode
    contentFlickableInteractive: !touchUiProfile.directTouch || !screenSpaceMode || screenSpaceKeyboardVisible
        || loader.height * loader.contentScale > pane.scrollHeight + 1
    TabletSurfaceGeometry { id: surfaceGeometry; profile: touchUiProfile }

    function refreshInputMethodGeometry() {
        var editor = inputWindow ? inputWindow.activeFocusItem : null;
        if (!screenSpaceMode || !editor) { return; }
        // Ancestor scrolling does not change the editor's local cursor rect.
        // Publish its new scene position after the pane/layout update settles.
        Qt.callLater(function() {
            if (screenSpaceMode && editor && inputWindow && inputWindow.activeFocusItem === editor) {
                Qt.inputMethod.update(Qt.ImCursorRectangle | Qt.ImAnchorRectangle);
            }
        });
    }

    function revealFocusedEditor() {
        if (!screenSpaceMode) { return; }
        if (!screenSpaceKeyboardVisible) {
            return;
        }
        if (inputWindow && inputWindow.activeFocusItem) {
            pane.ensureEditorVisible(inputWindow.activeFocusItem, 8);
            refreshInputMethodGeometry();
        }
    }
    // Android reports IME insets after focus and may animate them. Wait until
    // the page has its new geometry before exposing its focused editor.
    Timer { id: editorReveal; interval: 50; onTriggered: revealFocusedEditor() }
    onScreenSpaceKeyboardVisibleChanged: {
        // Editor focus precedes native IME visibility. Reset only when the
        // keyboard actually hides, so focusing a scrolled field cannot move
        // it away before Android reports the new keyboard geometry.
        if (screenSpaceMode && !screenSpaceKeyboardVisible) {
            pane.resetContentPosition();
            refreshInputMethodGeometry();
        }
        editorReveal.restart();
    }
    onScreenSpaceImeInsetBottomChanged: editorReveal.restart()
    Connections {
        target: tabletRoot.inputWindow
        function onActiveFocusItemChanged() { editorReveal.restart(); }
    }
    Connections {
        target: tabletRoot.inputWindow ? tabletRoot.inputWindow.activeFocusItem : null
        ignoreUnknownSignals: true
        // A multiline editor can shrink without changing focus or IME insets.
        // Follow its cursor after layout settles, including after clearing a
        // draft that was focused again while the keyboard was hidden.
        function onCursorRectangleChanged() { editorReveal.restart(); }
        function onHeightChanged() { editorReveal.restart(); }
    }

    function setScreenSpaceMode(value) {
        screenSpaceMode = value
        frame.visible = !value
        if (value) {
            // Windows.Window repositions newly visible framed windows so their
            // hidden title decoration remains on-screen. Reassert the real
            // screen origin after that visibility pass for the frameless
            // Android presenter.
            Qt.callLater(alignScreenSpaceWindow)
        }
    }

    function alignScreenSpaceWindow() {
        if (screenSpaceMode) {
            x = surfaceGeometry.x
            y = surfaceGeometry.y
            if (surfaceGeometry.valid) {
                width = surfaceGeometry.width
                height = surfaceGeometry.height
            }
        }
    }

    onVisibleChanged: if (visible && screenSpaceMode) Qt.callLater(alignScreenSpaceWindow)
    Connections {
        target: tabletRoot
        function onShownChanged() {
            if (!tabletRoot.shown) {
                tabletRoot._releaseScreenSpaceInput();
                tabletRoot._retireInlineSource();
            }
            // Host/window closes can bypass the navigation footer. Release the
            // shared mobile input capture whenever the tablet is dismissed.
            // Observe the requested state, not visibility during a fade.
            if (tabletRoot.screenSpaceMode && !tabletRoot.shown
                    && tabletProxy && tabletProxy.tabletShown) {
                tabletProxy.hideAndroidTablet()
            }
        }
    }
    Connections {
        target: surfaceGeometry
        function onXChanged() { if (screenSpaceMode) Qt.callLater(alignScreenSpaceWindow) }
        function onYChanged() { if (screenSpaceMode) Qt.callLater(alignScreenSpaceWindow) }
        function onWidthChanged() { if (screenSpaceMode) Qt.callLater(alignScreenSpaceWindow) }
        function onHeightChanged() { if (screenSpaceMode) Qt.callLater(alignScreenSpaceWindow) }
    }

    Settings {
        id: settings
        category: "WindowRoot.Windows"
        property real width: 480
        property real height: 706
    }

    onResizableChanged: {
        // TabletProxy uses setResizable(false) when loading most tablet apps.
        // In Android screen-space mode that must not restore the historical
        // 480x706 desktop window over the full physical surface.
        if (screenSpaceMode) {
            return
        }
        if (!resizable) {
            // restore default size
            settings.width = tabletRoot.width
            settings.height = tabletRoot.height
            tabletRoot.width = 480
            tabletRoot.height = 706
        } else {
            tabletRoot.width = settings.width
            tabletRoot.height = settings.height
        }
    }

    signal showDesktop();

    function setResizable(value) {
        tabletRoot.resizable = value;
    }

    function setMenuProperties(rootMenu, subMenu) {
        tabletRoot.rootMenu = rootMenu;
        tabletRoot.subMenu = subMenu;
    }

    function loadSource(url) {
        _releaseScreenSpaceInput();
        _retireInlineSource();
        var restoringPrevious = semanticBackTarget !== "" && semanticBackTarget === url
        semanticBackTarget = ""
        if (url === "hifi/tablet/TabletHome.qml") {
            semanticSourceHistory = []
        } else if (!restoringPrevious && loader.source !== "" && loader.source !== url) {
            semanticSourceHistory = semanticSourceHistory.concat([loader.source])
        }
        loader.load(url)
    }

    function returnToPreviousSemanticScreen() {
        if (semanticBackTarget !== "") { return true }
        if (loader.item && typeof loader.item.handleTabletBack === "function"
                && loader.item.handleTabletBack() === true) {
            return true
        }
        if (loader.source === "hifi/tablet/TabletHome.qml") {
            tabletProxy.hideAndroidTablet()
            return true
        }
        if (semanticSourceHistory.length === 0) {
            tabletProxy.gotoHomeScreen()
            return true
        }
        var previous = semanticSourceHistory[semanticSourceHistory.length - 1]
        semanticSourceHistory = semanticSourceHistory.slice(0, -1)
        semanticBackTarget = previous
        // Use the proxy so its current source/state and screenChanged clients
        // agree with the page shown by the loader after Back.
        if (previous === "hifi/tablet/TabletHome.qml") {
            tabletProxy.gotoHomeScreen()
        } else {
            tabletProxy.loadQMLSource(previous)
        }
        return true
    }

    // Shared native Web callers use this callback for both tablet presenters.
    function returnToPreviousApp() {
        return returnToPreviousSemanticScreen();
    }

    function loadWebContent(source, url, injectJavaScriptUrl, nativeSource) {
        if (loader.source !== "" && loader.source !== source) {
            semanticSourceHistory = semanticSourceHistory.concat([loader.source]);
        }
        _releaseScreenSpaceInput();
        if (_inlineSource) {
            if (_inlineSource === nativeSource) { _inlineSource.suspend(); }
            else { _inlineSource.retire(); }
        }
        _inlineSource = nativeSource || null;
        var ticket = {};
        _webLoadTicket = ticket;
        loader.load(source, function() {
            // The native surface may invoke this callback before visual
            // parenting and completeCreate. Wait for real ancestry, while the
            // page URL remains empty and cannot create a native navigation.
            Qt.callLater(function() {
                if (_webLoadTicket !== ticket) { return; }
                if (nativeSource && loader.item.hasOwnProperty("inlineDocument")) {
                    loader.item.sourceIdentity = nativeSource.sourceIdentity;
                    if (nativeSource.bind(loader.item)) {
                        loader.item.inlineDocument = Qt.binding(function() { return nativeSource.document; });
                    }
                }
                loader.item.scriptURL = injectJavaScriptUrl;
                loader.item.url = url;
                if (loader.item.hasOwnProperty("closeButtonVisible")) {
                    loader.item.closeButtonVisible = false;
                }
            
                screenChanged("Web", url);
            });
        });
    }

    function loadWebBase(url, injectJavaScriptUrl, nativeSource) {
        loadWebContent("hifi/tablet/TabletWebView.qml", url, injectJavaScriptUrl, nativeSource);
    }

    function loadTabletWebBase(url, injectJavaScriptUrl, nativeSource) {
        loadWebContent("hifi/tablet/BlocksWebView.qml", url, injectJavaScriptUrl, nativeSource);
    }

    // used to send a message from qml to interface script.
    signal sendToScript(var message);

    // used to receive messages from interface script
    function fromScript(message) {
        if (loader.item !== null) {
            if (loader.item.hasOwnProperty("fromScript")) {
                loader.item.fromScript(message);
            }
        }
    }

    SoundEffect {
        id: buttonClickSound
        volume: 0.1
        source: "../../../sounds/Gamemaster-Audio-button-click.wav"
    }

    footer: TabletNavigation {
        width: parent.width
        shown: touchUiProfile.directTouch && tabletRoot.screenSpaceMode
            && loader.source !== "" && loader.source !== "hifi/tablet/TabletHome.qml"
        contentScale: tabletRoot.screenSpaceContentScale
        backVisible: !loader.item || !loader.item.hasOwnProperty("currentPage")
        onBackRequested: tabletRoot.returnToPreviousSemanticScreen()
        onHomeRequested: tabletProxy.gotoHomeScreen()
        onCloseRequested: tabletProxy.hideAndroidTablet()
    }

    function playButtonClickSound() {
        // Because of the asynchronous nature of initalization, it is possible for this function to be
        // called before the C++ has set the globalPosition context variable.
        if (typeof globalPosition !== 'undefined') {
            buttonClickSound.play(globalPosition);
        }
    }

    function setUsername(newUsername) {
        username = newUsername;
    }

    // Hook up callback for clara.io download from the marketplace.
    Connections {
        id: eventBridgeConnection
        target: eventBridge
        function onWebEventReceived(message) {
            if (typeof message === "string" && message.slice(0, 17) === "CLARA.IO DOWNLOAD") {
                ApplicationInterface.addAssetToWorldFromURL(message.slice(18));
            }
        }
    }

    TabletPageLoader {
        id: loader
        surface: tabletRoot.pageSurface
        rootMenu: tabletRoot.rootMenu
        subMenu: tabletRoot.subMenu
        sharedTouchNavigation: tabletRoot.screenSpaceMode && touchUiProfile.directTouch
        onScreenChanged: function(type, url) { tabletRoot.screenChanged(type, url) }
        onSendToScript: function(message) { tabletRoot.sendToScript(message) }
        onHomeRequested: tabletProxy.gotoHomeScreen()
        // Retain Phone diagnostics on the shared loader's lifecycle signals.
        onSourceChanged: if (tabletRoot.screenSpaceMode) {
            console.warn("OVT_PHONE_TABLET_LOAD " + (source === "hifi/tablet/TabletGeneralPreferences.qml" ? 1 : source === "" ? 2 : 0));
        }
        onLoaded: if (tabletRoot.screenSpaceMode) {
            Qt.callLater(function() {
                var item = loader.item;
                if (!item) { return; }
                console.warn("OVT_PHONE_TABLET_PAGE " + Math.round(item.width) + " " + Math.round(item.height) + " " + (item.visible ? 1 : 0) + " " + (typeof item.depth === "number" ? item.depth : -1));
                for (var i = 0; i < item.children.length; ++i) {
                    var child = item.children[i];
                    console.warn("OVT_PHONE_TABLET_CHILD " + i + " " + Math.round(child.width) + " " + Math.round(child.height) + " " + (child.visible ? 1 : 0));
                }
            });
        }
        readonly property real contentScale: tabletRoot.screenSpaceMode
            ? tabletRoot.screenSpaceContentScale : 1.0
        readonly property real pageMinimumHeight: tabletRoot.screenSpaceMode && item
            && typeof item.screenSpaceMinimumContentHeight === "number"
            && isFinite(item.screenSpaceMinimumContentHeight)
                ? Math.max(0, item.screenSpaceMinimumContentHeight) : 0
        transformOrigin: Item.TopLeft
        scale: contentScale
        // Do not collapse forms to zero height when the landscape IME leaves
        // fewer pixels than their header and navigation need. Keep the page
        // laid out and scroll its actual focused field into the small viewport.
        height: Math.max(pane.scrollHeight / contentScale,
            tabletRoot.screenSpaceMode && tabletRoot.screenSpaceKeyboardVisible ? 360 : 0,
            pageMinimumHeight)
        onHeightChanged: editorReveal.restart()
        width: pane.contentWidth / contentScale
        // ScrollingWindow reparents its content into the Flickable.
        onParentChanged: {
            if (parent) {
                anchors.left = Qt.binding(function() { return parent.left })
                anchors.top = Qt.binding(function() { return parent.top })
            } else {
                anchors.left = undefined
                anchors.top = undefined
            }
        }
    }


    implicitWidth: 480
    implicitHeight: 706
}
