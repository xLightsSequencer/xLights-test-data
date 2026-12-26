#!/usr/bin/env python3
"""Generate the 'basic' synthetic show: three tiny models and one sequence per
effect plus a few layering/transition sequences. Output is committed; re-run
only when deliberately changing the corpus (and then regenerate the render
manifest in the xLights repo)."""
import os, sys
from xml.sax.saxutils import quoteattr

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shows", "basic")
DURATION_MS = 2000
STEP_MS = 50

MODELS = [
    # name, attrs
    ("Matrix", dict(DisplayAs="Horiz Matrix", parm1="20", parm2="20", parm3="1", StartSide="B", Dir="L",
                    StartChannel="1", WorldPosX="0", WorldPosY="0", WorldPosZ="0", ScaleX="1", ScaleY="1", ScaleZ="1")),
    ("Line", dict(DisplayAs="Single Line", parm1="1", parm2="50", parm3="1", StartSide="B", Dir="L",
                  StartChannel="1201", WorldPosX="0", WorldPosY="-200", WorldPosZ="0", X2="200", Y2="0", Z2="0")),
    ("Tree", dict(DisplayAs="Tree 360", parm1="16", parm2="20", parm3="1", StartSide="B", Dir="L",
                  TreeBottomTopRatio="6.0", TreePerspective="0.2",
                  StartChannel="1351", WorldPosX="300", WorldPosY="0", WorldPosZ="0", ScaleX="1", ScaleY="1", ScaleZ="1")),
]

def rgbeffects():
    out = ['<?xml version="1.0"?>', '<xrgb>', '  <models type="rgb_effects">']
    for name, a in MODELS:
        attrs = dict(StringType="RGB Nodes", Antialias="1", PixelSize="2", Transparency="0",
                     LayoutGroup="Default", Controller="No Controller", versionNumber="7")
        attrs.update(a)
        attrs["name"] = name
        out.append("    <model " + " ".join(f"{k}={quoteattr(v)}" for k, v in attrs.items()) + " />")
    out += ['  </models>', '  <effects version="0007" />', '  <palettes />', '  <views />', '  <perspectives />', '  <settings />', '</xrgb>', '']
    return "\n".join(out)

def networks():
    return """<?xml version="1.0" encoding="UTF-8"?>
<Networks computer="test" GlobalFPPProxy="" GlobalForceLocalIP="" AutoUpdateFromBase="0" BaseShowDir="" BaseShowDirRelative="" BaseControllersSyncedTime="">
	<Controller Id="1" Name="Test" Description="" Type="Ethernet" Vendor="Falcon" Model="F16V3" Variant="No Expansion Boards" AutoSize="1" FromBase="0" FullxLightsControl="TRUE" DefaultBrightnessUnderFullControl="100" DefaultGammaUnderFullControl="1" ActiveState="Active" AutoLayout="1" AutoUpload="0" SuppressDuplicates="0" Monitor="0" IP="127.0.0.1" Protocol="DDP" FPPProxy="" Priority="100" Version="1" Expanded="FALSE" UPS="FALSE" ForceLocalIP="">
		<network ChannelsPerPacket="1440" KeepChannelNumbers="1" ComPort="127.0.0.1" BaudRate="1" NetworkType="DDP" MaxChannels="4000" Enabled="Yes" FPPProxy="" />
	</Controller>
</Networks>
"""

PALETTE = ("C_BUTTON_Palette1=#ff0000,C_BUTTON_Palette2=#00ff00,C_BUTTON_Palette3=#0000ff,"
           "C_BUTTON_Palette4=#ffff00,C_BUTTON_Palette5=#ffffff,C_BUTTON_Palette6=#ff00ff,"
           "C_BUTTON_Palette7=#00ffff,C_BUTTON_Palette8=#ff8000,"
           "C_CHECKBOX_Palette1=1,C_CHECKBOX_Palette2=1,C_CHECKBOX_Palette3=1,C_CHECKBOX_Palette4=0,"
           "C_CHECKBOX_Palette5=0,C_CHECKBOX_Palette6=0,C_CHECKBOX_Palette7=0,C_CHECKBOX_Palette8=0")

class Seq:
    def __init__(self, comment):
        self.comment = comment
        self.db = []          # effect settings strings
        self.layers = {}      # model -> list of layers; layer = list of effect xml

    def add(self, model, layer, name, settings="", start=0, end=DURATION_MS):
        if settings not in self.db:
            self.db.append(settings)
        ref = self.db.index(settings)
        layers = self.layers.setdefault(model, [])
        while len(layers) <= layer:
            layers.append([])
        layers[layer].append(f'<Effect ref="{ref}" name="{name}" startTime="{start}" endTime="{end}" palette="0" />')

    def xml(self):
        o = ['<?xml version="1.0"?>',
             '<xsequence BaseChannel="0" ChanCtrlBasic="0" ChanCtrlColor="0" FixedPointTiming="1" ModelBlending="true">',
             '  <head>', '    <version>2026.14</version>', '    <author />', '    <author-email />', '    <author-website />',
             '    <song />', '    <artist />', '    <album />', '    <MusicURL />',
             f'    <comment>{self.comment}</comment>', f'    <sequenceTiming>{STEP_MS} ms</sequenceTiming>',
             '    <sequenceType>Animation</sequenceType>', '    <mediaFile />',
             f'    <sequenceDuration>{DURATION_MS/1000:.3f}</sequenceDuration>', '    <imageDir />', '  </head>',
             '  <ColorPalettes>', f'    <ColorPalette>{PALETTE}</ColorPalette>', '  </ColorPalettes>', '  <EffectDB>']
        for s in self.db:
            o.append(f'    <Effect>{s}</Effect>')
        o += ['  </EffectDB>', '  <SequenceMedia />', '  <DisplayElements>']
        for m in self.layers:
            o.append(f'    <Element collapsed="false" type="model" name="{m}" visible="true" />')
        o += ['  </DisplayElements>', '  <ElementEffects>']
        for m, layers in self.layers.items():
            o.append(f'    <Element type="model" name="{m}">')
            for l in layers:
                o.append('      <EffectLayer>')
                o += ['        ' + e for e in l]
                o.append('      </EffectLayer>')
            o.append('    </Element>')
        o += ['  </ElementEffects>', '  <lastView>0</lastView>', '</xsequence>', '']
        return "\n".join(o)

# effect name -> settings. Empty = defaults. Only effects that need no external
# files / audio / timing tracks, and are deterministic on the CPU path.
EFFECTS = ["On", "Off", "Bars", "Butterfly", "Candle", "Circles", "Color Wash", "Curtain", "Fan", "Fill", "Fire",
           "Fireworks", "Galaxy", "Garlands", "Life", "Lightning", "Lines", "Marquee", "Meteors",
           "Morph", "Pinwheel", "Plasma", "Ripple", "Shimmer", "Shockwave", "Snowflakes", "Snowstorm", "Spirals",
           "Spirograph", "Strobe", "Tendril", "Tree", "Twinkle", "Wave"]
# Canvas-mode effects distort the layers *below* them (higher layer index), so
# they need Bars underneath and the Canvas blend option on.
CANVAS_EFFECTS = ["Adjust", "Kaleidoscope", "Warp"]

def fname(n):
    return n.lower().replace(" ", "_")

def main():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "xlights_rgbeffects.xml"), "w").write(rgbeffects())
    open(os.path.join(OUT, "xlights_networks.xml"), "w").write(networks())
    for e in EFFECTS:
        s = Seq(f"effect {e} with default settings")
        for m, _ in MODELS:
            s.add(m, 0, e, "T_CHOICE_LayerMethod=Normal")
        open(os.path.join(OUT, f"effect_{fname(e)}.xsq"), "w").write(s.xml())
    for e in CANVAS_EFFECTS:
        s = Seq(f"canvas effect {e} over Bars")
        for m, _ in MODELS:
            s.add(m, 0, e, "T_CHECKBOX_Canvas=1,T_CHOICE_LayerMethod=Normal")
            s.add(m, 1, "Bars", "T_CHOICE_LayerMethod=Normal")
        open(os.path.join(OUT, f"canvas_{fname(e)}.xsq"), "w").write(s.xml())
    # The blend method is a property of the upper layer (layer 0) and describes
    # how it combines with the layer below it.
    for method in ["Normal", "Effect 1", "Effect 2", "1 reveals 2", "2 reveals 1", "Shadow 1 on 2", "Shadow 2 on 1",
                   "Layered", "Average", "Bottom-Top", "Left-Right", "Additive", "Subtractive", "Max", "Min"]:
        s = Seq(f"layer method {method}")
        for m, _ in MODELS:
            s.add(m, 0, "Bars", f"T_CHOICE_LayerMethod={method},T_SLIDER_EffectLayerMix=50")
            s.add(m, 1, "Wave", "T_CHOICE_LayerMethod=Normal")
        open(os.path.join(OUT, f"layers_{fname(method.replace('-', '_'))}.xsq"), "w").write(s.xml())
    # transitions (on a non-uniform effect so a transition can't hide in a flat colour)
    for t in ["Fade", "Wipe", "Clock", "Slide Bars", "Slide Checks", "Circle Explode", "Circles", "Blinds", "Blend", "Fold",
              "Dissolve", "Zoom", "Bow Tie", "Doorway", "Pinwheel", "Star", "Square Explode", "Circular Swirl"]:
        s = Seq(f"transition {t}")
        for m, _ in MODELS:
            s.add(m, 0, "Bars",
                  f"T_CHOICE_In_Transition_Type={t},T_CHOICE_Out_Transition_Type={t},"
                  "T_TEXTCTRL_Fadein=0.50,T_TEXTCTRL_Fadeout=0.50")
        open(os.path.join(OUT, f"transition_{fname(t)}.xsq"), "w").write(s.xml())
    # Layer blur. Marquee leaves gaps between its bands, so the blur spreads both
    # colour and alpha. Blur 2, and any blur on a buffer 6 pixels or less on one
    # side (the line, and the 20x5 / 16x5 sub-buffers), is an integer window sum;
    # other blurs use a separate floating point path (blur_large).
    narrow = ",B_CUSTOM_SubBuffer=0.00x0.00x100.00x25.00"
    blurs = [("blur_2", "Marquee", "B_SLIDER_Blur=2", "")]
    for b in (3, 4, 8):
        blurs.append((f"blur_{b}_narrow", "Marquee", f"B_SLIDER_Blur={b}", narrow))
    # A persistent layer blurs its own output again on every frame, so an
    # off-centre window would drift.
    blurs.append(("blur_2_persistent", "Curtain", "B_SLIDER_Blur=2,T_CHECKBOX_OverlayBkg=1", ""))
    for name, e, settings, sub in blurs:
        s = Seq(f"{name.replace('_', ' ')} on {e}")
        for m, _ in MODELS:
            s.add(m, 0, e, settings + (sub if m != "Line" else "") + ",T_CHOICE_LayerMethod=Normal")
        open(os.path.join(OUT, f"{name}.xsq"), "w").write(s.xml())
    s = Seq("blur large on Marquee")
    for m in ("Matrix", "Tree"):
        s.add(m, 0, "Marquee", "B_SLIDER_Blur=8,T_CHOICE_LayerMethod=Normal")
    open(os.path.join(OUT, "blur_large.xsq"), "w").write(s.xml())

if __name__ == "__main__":
    main()
