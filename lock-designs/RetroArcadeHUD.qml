// Retro Arcade — 1981 Vector Noir — Asymmetric High-Score HUD Lockscreen Design
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Anchored bottom-left to mirror the offset typography column of Retro Arcade
// Vector Noir plates, mimicking a 1981 coin-op HIGH SCORE / INSERT COIN HUD
// while keeping the framed arcade photography completely unobstructed.
// Edit here or with:
//   omarchy-shell lock editDesign my-retroarcadehud
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 2

  readonly property int marginX: Math.round(Math.max(48, width * 0.052))
  readonly property int marginY: Math.round(Math.max(44, height * 0.062))
  readonly property int panelWidth: Math.min(440, Math.round(width * 0.32))

  // Retro Arcade — Phosphor Black & Vector Noir Palette
  readonly property color phosphorBlack: "#0a0b10"
  readonly property color cabinetShadow: "#111420"
  readonly property color crtBezel: "#1a1f33"
  readonly property color cobaltGlow: "#1d2a44"
  readonly property color hudPanel: Qt.rgba(10 / 255, 11 / 255, 16 / 255, 0.89)
  readonly property color bezelGlass: Qt.rgba(17 / 255, 20 / 255, 32 / 255, 0.93)
  readonly property color shadowVoid: Qt.rgba(3 / 255, 4 / 255, 8 / 255, 0.95)
  readonly property color phosphorWhite: "#e6edf7"
  readonly property color vectorWhite: "#f7faff"
  readonly property color scanlineGray: "#6e7b99"
  readonly property color mutedSlate: "#8e9bb8"
  readonly property color crtCyan: "#00d4ff"
  readonly property color brightCyan: "#5ee6ff"
  readonly property color arcadeAmber: "#ffc83d"
  readonly property color brightAmber: "#ffd970"
  readonly property color laserRed: "#ff2a55"
  readonly property color brightRed: "#ff5c7c"
  readonly property color phosphorGreen: "#22e58b"

  readonly property string monoFont: {
    var fams = Qt.fontFamilies()
    var preferred = ["JetBrainsMono Nerd Font", "Adwaita Mono", "Liberation Mono", "DejaVu Sans Mono"]
    for (var i = 0; i < preferred.length; i++) {
      if (fams.indexOf(preferred[i]) !== -1) return preferred[i]
    }
    return "monospace"
  }

  property bool useImperial: true

  function parseWeatherUnit(jsonText) {
    try {
      var cfg = JSON.parse(jsonText)
      if (cfg && Array.isArray(cfg.plugins)) {
        for (var i = 0; i < cfg.plugins.length; i++) {
          var p = cfg.plugins[i]
          if (p && p.id === "io.github.sirjul1337.lock-explorer" && typeof p.weatherUnit === "string") {
            var pu = p.weatherUnit.toLowerCase()
            if (pu === "metric" || pu === "c") return false
            if (pu === "imperial" || pu === "f") return true
          }
        }
      }
      var layout = cfg && cfg.bar && cfg.bar.layout
      if (layout && typeof layout === "object") {
        var zones = Object.keys(layout)
        for (var z = 0; z < zones.length; z++) {
          var list = layout[zones[z]]
          if (!Array.isArray(list)) continue
          for (var j = 0; j < list.length; j++) {
            var entry = list[j]
            if (entry && entry.id === "omarchy.weather" && typeof entry.unit === "string") {
              var u = entry.unit.toLowerCase()
              if (u === "metric") return false
              if (u === "imperial") return true
            }
          }
        }
      }
    } catch (e) {}
    return true
  }

  CappedFile {
    path: Quickshell.env("HOME") + "/.config/omarchy/shell.json"
    maxBytes: 65536
    onLoaded: lock.useImperial = lock.parseWeatherUnit(text())
  }

  LiveWeather {
    id: weather
    lock: lock
  }

  readonly property string weatherTemp: weather.current
    ? (lock.useImperial ? weather.current.temp_F + "°F" : weather.current.temp_C + "°C")
    : ""
  readonly property string weatherDisplay: weatherTemp.length > 0
    ? (weather.condition.length > 0 ? weatherTemp + "  •  " + weather.condition.toUpperCase() : weatherTemp)
    : ""

  readonly property bool activeInput: lock.authenticatingPassword || lock.passwordText.length > 0

  // 1. Crisp wallpaper presentation (minimal blur/dim so framed arcade plates shine)
  Wallpaper {
    anchors.fill: parent
    lock: lock
    blur: 0.02
    dim: 0.06
    contrast: 0.02
    vignette: true
    vignetteTop: 0.12
    vignetteMiddle: 0.02
    vignetteBottom: 0.24
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Top-Left 1981 Arcade High-Score Marquee Bar
  Row {
    anchors.left: parent.left
    anchors.top: parent.top
    anchors.leftMargin: lock.marginX
    anchors.topMargin: Math.round(lock.marginY * 0.78)
    opacity: lock.snapshotMode ? 0 : 1
    spacing: 12
    layer.enabled: true
    layer.effect: MultiEffect {
      shadowEnabled: true
      shadowColor: lock.shadowVoid
      shadowBlur: 0.85
      shadowVerticalOffset: 2
    }

    Rectangle {
      width: 7
      height: 7
      anchors.verticalCenter: parent.verticalCenter
      color: lock.activeInput ? lock.arcadeAmber : lock.crtCyan
    }

    Text {
      text: lock.fingerprintConfigured ? "󰆠" : "󰌾"
      textFormat: Text.PlainText
      color: lock.arcadeAmber
      font.family: Style.font.family
      font.pixelSize: Style.font.subtitle
      anchors.verticalCenter: parent.verticalCenter
    }

    Text {
      text: lock.fingerprintConfigured
        ? lock.fingerprintHint(lock.tr("BIOMETRIC READY")).toUpperCase()
        : "1UP  //  HI-SCORE 198100  //  INSERT COIN"
      textFormat: Text.PlainText
      color: lock.withAlpha(lock.vectorWhite, 0.90)
      font.family: lock.monoFont
      font.pixelSize: Style.font.subtitle
      font.weight: Font.Bold
      font.letterSpacing: 2.6
      anchors.verticalCenter: parent.verticalCenter
    }
  }

  // 3. Asymmetric Bottom-Left High-Score HUD & Auth Column
  Rectangle {
    id: hudBlock
    anchors.left: parent.left
    anchors.bottom: parent.bottom
    anchors.leftMargin: lock.marginX
    anchors.bottomMargin: lock.marginY
    width: lock.panelWidth
    height: blockCol.implicitHeight + 52
    radius: 2
    color: lock.hudPanel
    border.width: 2
    border.color: lock.withAlpha(lock.crtCyan, 0.72)

    // Left vertical Electric CRT Cyan + Arcade Amber arcade spine
    Rectangle {
      anchors.left: parent.left
      anchors.top: parent.top
      anchors.bottom: parent.bottom
      anchors.margins: 5
      width: 3
      color: lock.activeInput ? lock.arcadeAmber : lock.crtCyan
    }

    // Inner Arcade Amber hairline border
    Rectangle {
      anchors.fill: parent
      anchors.margins: 5
      color: "transparent"
      border.width: 1
      border.color: lock.withAlpha(lock.arcadeAmber, 0.36)
    }

    // Top-right & bottom-right pixel corner pips
    Rectangle { x: parent.width - 14; y: 10; width: 4; height: 4; color: lock.arcadeAmber }
    Rectangle { x: parent.width - 14; y: parent.height - 14; width: 4; height: 4; color: lock.crtCyan }

    Column {
      id: blockCol
      anchors.left: parent.left
      anchors.right: parent.right
      anchors.verticalCenter: parent.verticalCenter
      anchors.leftMargin: 28
      anchors.rightMargin: 24
      spacing: 12

      // High-Score / Credit header row
      Row {
        visible: !lock.hideTime
        width: parent.width
        spacing: 10

        Text {
          text: "1UP // VECTOR HUD"
          textFormat: Text.PlainText
          color: lock.crtCyan
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.84)
          font.weight: Font.Bold
          font.letterSpacing: 2.8
        }

        Item { width: 8; height: 1 }

        Text {
          text: "CREDIT 01"
          textFormat: Text.PlainText
          color: lock.arcadeAmber
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.84)
          font.weight: Font.Bold
          font.letterSpacing: 2.6
        }
      }

      // Large Phosphor Clock (HH:mm)
      Text {
        visible: !lock.hideTime
        width: parent.width
        text: lock.clock("HH:mm")
        textFormat: Text.PlainText
        color: lock.vectorWhite
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 5.6)
        font.weight: Font.Bold
        font.letterSpacing: 5
        minimumPixelSize: 28
        fontSizeMode: Text.HorizontalFit
        lineHeight: 0.94
        layer.enabled: true
        layer.effect: MultiEffect {
          shadowEnabled: true
          shadowColor: lock.shadowVoid
          shadowBlur: 0.9
          shadowVerticalOffset: 3
        }
      }

      // 1981 Arcade Life / Status Telemetry Strip (3 pixel starfighter icons + status bars)
      Rectangle {
        visible: !lock.hideTime
        width: parent.width
        height: 24
        color: lock.withAlpha(lock.cabinetShadow, 0.92)
        border.width: 1
        border.color: lock.withAlpha(lock.crtCyan, 0.45)

        Row {
          anchors.left: parent.left
          anchors.leftMargin: 10
          anchors.verticalCenter: parent.verticalCenter
          spacing: 8

          // 3 tiny vector starfighter ship icons
          Repeater {
            model: 3
            Canvas {
              width: 12
              height: 14
              property color shipCol: index < 2 ? lock.crtCyan : lock.arcadeAmber
              onPaint: {
                var ctx = getContext("2d")
                ctx.reset()
                ctx.fillStyle = shipCol
                ctx.beginPath()
                ctx.moveTo(6, 1)
                ctx.lineTo(11, 12)
                ctx.lineTo(6, 9)
                ctx.lineTo(1, 12)
                ctx.closePath()
                ctx.fill()
              }
            }
          }
        }

        // Right-aligned INSERT COIN micro label + phosphor LED pips
        Row {
          anchors.right: parent.right
          anchors.rightMargin: 10
          anchors.verticalCenter: parent.verticalCenter
          spacing: 8

          Text {
            text: "INSERT COIN"
            textFormat: Text.PlainText
            color: lock.arcadeAmber
            font.family: lock.monoFont
            font.pixelSize: Math.round(Style.font.baseSize * 0.72)
            font.weight: Font.Bold
            font.letterSpacing: 2.2
            anchors.verticalCenter: parent.verticalCenter
          }

          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.phosphorGreen }
          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.crtCyan }
          Rectangle { width: 5; height: 5; anchors.verticalCenter: parent.verticalCenter; color: lock.laserRed }
        }
      }

      // Date + live weather column
      Column {
        visible: !lock.hideTime
        spacing: 3

        Text {
          text: (lock.date("dddd") + "  //  " + lock.date("d MMM yyyy")).toUpperCase()
          textFormat: Text.PlainText
          color: lock.phosphorWhite
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.96)
          font.weight: Font.DemiBold
          font.letterSpacing: 2.0
        }

        Text {
          visible: lock.weatherDisplay.length > 0
          text: lock.weatherDisplay
          textFormat: Text.PlainText
          color: lock.brightAmber
          font.family: lock.monoFont
          font.pixelSize: Style.font.bodySmall
          font.letterSpacing: 1.8
        }
      }

      // Phosphor Black password field
      PasswordField {
        id: field
        lock: lock
        width: parent.width
        height: 46
        radius: 2
        outlineThickness: 2
        showLockGlyph: true
        shakeOnFail: true
        textAlignment: TextInput.AlignLeft
        placeholder: lock.tr("ENTER CODE")
        color: lock.bezelGlass
        textColor: lock.brightCyan
        mutedColor: lock.scanlineGray
        accentColor: lock.crtCyan
        errorColor: lock.brightRed
        outlineColor: lock.activeInput ? lock.arcadeAmber : lock.crtCyan
        outlineErrorColor: lock.laserRed
      }

      Binding {
        target: field.input
        property: "color"
        value: field.revealed ? lock.vectorWhite : lock.brightCyan
      }

      // Footer status row
      Row {
        width: parent.width
        spacing: 8
        opacity: lock.snapshotMode ? 0 : 1

        Rectangle {
          width: 12
          height: 2
          anchors.verticalCenter: parent.verticalCenter
          color: lock.failedAttempts > 0 ? lock.brightRed : lock.arcadeAmber
        }

        Text {
          text: lock.failedAttempts > 0
            ? lock.tr(lock.failedAttempts === 1 ? "1 FAILED ATTEMPT" : "%1 FAILED ATTEMPTS").arg(lock.failedAttempts)
            : (lock.userName.toUpperCase() + "  •  PRESS START / ENTER")
          textFormat: Text.PlainText
          color: lock.failedAttempts > 0 ? lock.brightRed : lock.withAlpha(lock.phosphorWhite, 0.82)
          font.family: lock.monoFont
          font.pixelSize: Style.font.bodySmall
          font.letterSpacing: 1.6
        }
      }
    }
  }
}
