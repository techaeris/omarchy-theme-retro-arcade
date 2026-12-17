// Retro Arcade — 1981 Vector Noir — Centered Cabinet Lockscreen Design
// Built for Omarchy Lockscreen Explorer (io.github.sirjul1337.lock-explorer).
// Features a centered phosphor-cyan & arcade-amber clock framed by double
// hairline borders and crisp pixel-bracket corners over Phosphor Black (#0a0b10),
// with CRT telemetry accents, date, and live weather readout.
// Edit here or with:
//   omarchy-shell lock editDesign my-retroarcadecabinet
import QtQuick
import QtQuick.Effects
import Quickshell
import qs.Commons
import "../plugins/io.github.sirjul1337.lock-explorer/designs"

DesignBase {
  id: lock
  inputItem: field.input
  chromeRadius: 2

  // Retro Arcade — Phosphor Black & Vector Noir Palette
  readonly property color phosphorBlack: "#0a0b10"
  readonly property color cabinetShadow: "#111420"
  readonly property color crtBezel: "#1a1f33"
  readonly property color cobaltGlow: "#1d2a44"
  readonly property color cardScrim: Qt.rgba(10 / 255, 11 / 255, 16 / 255, 0.90)
  readonly property color inputFill: Qt.rgba(17 / 255, 20 / 255, 32 / 255, 0.93)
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
    ? (weather.condition.length > 0 ? weatherTemp + "  //  " + weather.condition.toUpperCase() : weatherTemp)
    : ""

  readonly property bool activeInput: lock.authenticatingPassword || lock.passwordText.length > 0

  // 1. Active Retro Arcade wallpaper with dark-room CRT vignette
  Wallpaper {
    anchors.fill: parent
    lock: lock
    blur: 0.06
    dim: 0.22
    contrast: 0.04
    vignette: true
    vignetteTop: 0.26
    vignetteMiddle: 0.04
    vignetteBottom: 0.34
  }

  MouseArea {
    anchors.fill: parent
    hoverEnabled: true
    onClicked: { lock.wakeRequested(); lock.forcePasswordFocus() }
    onPositionChanged: lock.wakeRequested()
  }

  // 2. Centered CRT Cabinet Clock & Pixel-Bracket Card
  Rectangle {
    id: cabinetCard
    visible: !lock.hideTime
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.bottom: authStack.top
    anchors.bottomMargin: Math.round(Math.max(36, Math.min(72, lock.height * 0.056)))
    width: Math.max(cabinetCol.implicitWidth + 136, 540)
    height: cabinetCol.implicitHeight + 72
    radius: 2
    color: lock.cardScrim
    border.width: 2
    border.color: lock.withAlpha(lock.crtCyan, 0.78)
    clip: true

    // Inner Arcade Amber hairline border
    Rectangle {
      anchors.fill: parent
      anchors.margins: 7
      radius: 1
      color: "transparent"
      border.width: 1
      border.color: lock.withAlpha(lock.arcadeAmber, 0.58)
    }

    // Crisp Pixel-Bracket Corner Ticks (Cyan outer + Amber 4x4 registration pips)
    Rectangle { x: 14; y: 14; width: 18; height: 2; color: lock.arcadeAmber }
    Rectangle { x: 14; y: 14; width: 2; height: 18; color: lock.arcadeAmber }
    Rectangle { x: 18; y: 18; width: 4; height: 4; color: lock.crtCyan }

    Rectangle { x: parent.width - 32; y: 14; width: 18; height: 2; color: lock.arcadeAmber }
    Rectangle { x: parent.width - 16; y: 14; width: 2; height: 18; color: lock.arcadeAmber }
    Rectangle { x: parent.width - 22; y: 18; width: 4; height: 4; color: lock.crtCyan }

    Rectangle { x: 14; y: parent.height - 16; width: 18; height: 2; color: lock.arcadeAmber }
    Rectangle { x: 14; y: parent.height - 32; width: 2; height: 18; color: lock.arcadeAmber }
    Rectangle { x: 18; y: parent.height - 22; width: 4; height: 4; color: lock.crtCyan }

    Rectangle { x: parent.width - 32; y: parent.height - 16; width: 18; height: 2; color: lock.arcadeAmber }
    Rectangle { x: parent.width - 16; y: parent.height - 32; width: 2; height: 18; color: lock.arcadeAmber }
    Rectangle { x: parent.width - 22; y: parent.height - 22; width: 4; height: 4; color: lock.crtCyan }

    Column {
      id: cabinetCol
      anchors.centerIn: parent
      spacing: 10

      // Arcade cabinet eyebrow
      Row {
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 14

        Rectangle {
          width: 28; height: 2
          anchors.verticalCenter: parent.verticalCenter
          color: lock.crtCyan
        }

        Text {
          text: "RETRO ARCADE  //  1981 VECTOR NOIR"
          textFormat: Text.PlainText
          color: lock.arcadeAmber
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 0.88)
          font.weight: Font.Bold
          font.letterSpacing: 3.4
        }

        Rectangle {
          width: 28; height: 2
          anchors.verticalCenter: parent.verticalCenter
          color: lock.crtCyan
        }
      }

      // Centered Phosphor-Cyan & Vector-White Clock
      Row {
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 6

        Text {
          text: lock.clock("HH")
          textFormat: Text.PlainText
          color: lock.brightCyan
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 7.6)
          font.weight: Font.Bold
          font.letterSpacing: 6
          layer.enabled: true
          layer.effect: MultiEffect {
            shadowEnabled: true
            shadowColor: lock.shadowVoid
            shadowBlur: 0.9
            shadowVerticalOffset: 3
          }
        }

        Text {
          text: ":"
          textFormat: Text.PlainText
          color: lock.arcadeAmber
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 7.2)
          font.weight: Font.Bold
          anchors.verticalCenter: parent.verticalCenter
        }

        Text {
          text: lock.clock("mm")
          textFormat: Text.PlainText
          color: lock.vectorWhite
          font.family: lock.monoFont
          font.pixelSize: Math.round(Style.font.baseSize * 7.6)
          font.weight: Font.Bold
          font.letterSpacing: 6
          layer.enabled: true
          layer.effect: MultiEffect {
            shadowEnabled: true
            shadowColor: lock.shadowVoid
            shadowBlur: 0.9
            shadowVerticalOffset: 3
          }
        }
      }

      // Cyan hairline divider with centered Arcade Amber pixel diamond
      Item {
        anchors.horizontalCenter: parent.horizontalCenter
        width: Math.min(cabinetCard.width - 104, 420)
        height: 10

        Rectangle {
          anchors.verticalCenter: parent.verticalCenter
          width: parent.width
          height: 1
          color: lock.crtCyan
        }

        Rectangle {
          anchors.centerIn: parent
          width: 6
          height: 6
          rotation: 45
          color: lock.arcadeAmber
        }
      }

      // Date readout
      Text {
        anchors.horizontalCenter: parent.horizontalCenter
        topPadding: 2
        text: (lock.date("dddd") + "  •  " + lock.date("MMMM d, yyyy")).toUpperCase()
        textFormat: Text.PlainText
        color: lock.phosphorWhite
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 1.04)
        font.weight: Font.DemiBold
        font.letterSpacing: 2.8
      }

      // Live weather readout
      Text {
        visible: lock.weatherDisplay.length > 0
        anchors.horizontalCenter: parent.horizontalCenter
        topPadding: 2
        text: lock.weatherDisplay
        textFormat: Text.PlainText
        color: lock.brightAmber
        font.family: lock.monoFont
        font.pixelSize: Math.round(Style.font.baseSize * 0.94)
        font.letterSpacing: 2.2
      }
    }
  }

  // 3. Centered Phosphor Black Password Field & Status Footer
  Column {
    id: authStack
    anchors.horizontalCenter: parent.horizontalCenter
    anchors.verticalCenter: parent.verticalCenter
    anchors.verticalCenterOffset: Math.round(lock.height * 0.16)
    spacing: 14

    PasswordField {
      id: field
      lock: lock
      anchors.horizontalCenter: parent.horizontalCenter
      width: 360
      height: 50
      radius: 2
      outlineThickness: 2
      showLockGlyph: false
      shakeOnFail: true
      textAlignment: TextInput.AlignHCenter
      placeholder: lock.tr("INSERT PASSCODE")
      color: lock.inputFill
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

    Text {
      anchors.horizontalCenter: parent.horizontalCenter
      opacity: lock.snapshotMode ? 0 : 1
      text: lock.failedAttempts > 0
        ? lock.tr(lock.failedAttempts === 1 ? "1 FAILED ATTEMPT" : "%1 FAILED ATTEMPTS").arg(lock.failedAttempts)
        : (lock.userName.toUpperCase() + "  //  CREDIT 01  •  PRESS ENTER")
      textFormat: Text.PlainText
      color: lock.failedAttempts > 0 ? lock.brightRed : lock.withAlpha(lock.mutedSlate, 0.94)
      font.family: lock.monoFont
      font.pixelSize: Math.round(Style.font.baseSize * 0.90)
      font.weight: Font.DemiBold
      font.letterSpacing: 2.8
      layer.enabled: true
      layer.effect: MultiEffect {
        shadowEnabled: true
        shadowColor: lock.shadowVoid
        shadowBlur: 0.9
        shadowVerticalOffset: 2
      }
    }
  }
}
