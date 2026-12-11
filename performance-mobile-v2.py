#!/usr/bin/env python3
"""1.4.0: additional mobile resolution modes, diagnostics-ready profile, and touch polish."""
from pathlib import Path

def edit(path, old, new):
    p=Path(path)
    s=p.read_text()
    if s.count(old)!=1:
        raise RuntimeError(f"{path}: expected one anchor; got {s.count(old)}")
    p.write_text(s.replace(old,new,1))

# New option, keep the existing full, 75%, and 50% modes.
edit("common/graphics/renderer.cpp",'''  if(settings.vidResIndex==1)
    return 0.75;
  return 0.5;''','''  if(settings.vidResIndex==1)
    return 0.75;
#if defined(__IOS__)
  if(settings.vidResIndex==3)
    return 0.4f;
  if(settings.vidResIndex==4)
    return 0.35f;
  if(settings.vidResIndex==5)
    return 0.3f;
#endif
  return 0.5;''')
edit("common/graphics/renderer.cpp",'''  if(settings.vidResIndex==1)
    return Size(3*src.w/4, 3*src.h/4);
  return Size(src.w/2, src.h/2);''','''  if(settings.vidResIndex==1)
    return Size(3*src.w/4, 3*src.h/4);
#if defined(__IOS__)
  if(settings.vidResIndex==3)
    return Size(std::max(1,2*src.w/5), std::max(1,2*src.h/5));
  if(settings.vidResIndex==4)
    return Size(std::max(1,7*src.w/20), std::max(1,7*src.h/20));
  if(settings.vidResIndex==5)
    return Size(std::max(1,3*src.w/10), std::max(1,3*src.h/10));
#endif
  return Size(src.w/2, src.h/2);''')
edit("common/ui/gamemenu.cpp",'''  set("MENUITEM_VID_RESOLUTION_CHOICE", "full|upscale(75%)|upscale(half)");''','''#if defined(__IOS__)
  set("MENUITEM_VID_RESOLUTION_CHOICE", "full|upscale(75%)|upscale(50%)|performance(40%)|turbo(35%)|ultra(30%)");
#else
  set("MENUITEM_VID_RESOLUTION_CHOICE", "full|upscale(75%)|upscale(half)");
#endif''')
edit("common/gothic.cpp","constexpr int iosProfileVersion = 5;","constexpr int iosProfileVersion = 7;")
edit("common/gothic.cpp",'''  if(iosProfileChanged) {
    iniFile->set("INTERNAL", "iosProfileVersion", iosProfileVersion);''','''  if(oldIosProfileVersion<6) {
    iniFile->set("INTERNAL", "vidResIndex", 3);
    iosProfileChanged = true;
    }
  if(oldIosProfileVersion<7) {
    iniFile->set("INTERNAL", "vidResIndex", 4);
    iniFile->set("ENGINE", "zMaxFps", 60);
    iosProfileChanged = true;
    }
  if(iosProfileChanged) {
    iniFile->set("INTERNAL", "iosProfileVersion", iosProfileVersion);''')

# Limit the far clip only in the new performance mode. Keep other modes intact.
edit("common/camera.cpp",'''float Camera::zFar() const {
  static float far = 100000.0f;''','''float Camera::zFar() const {
#if defined(__IOS__)
  const auto mobileRes = Gothic::settingsGetI("INTERNAL","vidResIndex");
  if(mobileRes==5)
    return 30000.f;
  if(mobileRes==4)
    return 35000.f;
  if(mobileRes==3)
    return 50000.f;
#endif
  static float far = 100000.0f;''')

# Keep direct lighting and valid shadow textures, but omit expensive shadow
# geometry in the low-resolution mode. Maps still clear to the normal far value.
edit("common/graphics/renderer.cpp",'''    if(view.mainLight().dir().y > Camera::minShadowY)
      view.drawShadow(cmd,fId,i);''','''#if defined(__IOS__)
    if(settings.vidResIndex>=3)
      continue;
#endif
    if(view.mainLight().dir().y > Camera::minShadowY)
      view.drawShadow(cmd,fId,i);''')

# Original lightweight vector icon art; no proprietary game assets copied.
edit("common/ui/padglyph.h",'''  // Convenience for the hint bar''','''  void drawMobile(Tempest::Painter& p, Btn b, int x, int y, int s,
                  std::string_view label, bool armed);

  // Convenience for the hint bar''')
edit("common/ui/padglyph.cpp",'''int PadGlyph::drawLabelled(''','''void PadGlyph::drawMobile(Painter& p, Btn b, int x, int y, int s,
                          std::string_view label, bool armed) {
  const float cx=float(x)+float(s)*0.5f, cy=float(y)+float(s)*0.5f, r=float(s)*0.46f;
  const Color ink(0.96f,0.96f,0.96f,0.90f);
  fillDisc(p,cx,cy,r,Color(0.05f,0.05f,0.05f,0.42f));
  fillRing(p,cx,cy,r,r*0.94f,Color(0.95f,0.95f,0.95f,0.60f));
  // Local coordinates in units of the button radius; build strokes as quads.
  auto line=[&](float ax,float ay,float bx,float by,float width=0.075f) {
    float dx=bx-ax,dy=by-ay;
    float len=std::sqrt(dx*dx+dy*dy);
    if(len<0.0001f) return;
    float nx=-dy/len*width,ny=dx/len*width;
    fillTri(p,cx+(ax+nx)*r,cy+(ay+ny)*r,cx+(ax-nx)*r,cy+(ay-ny)*r,cx+(bx-nx)*r,cy+(by-ny)*r,ink);
    fillTri(p,cx+(ax+nx)*r,cy+(ay+ny)*r,cx+(bx-nx)*r,cy+(by-ny)*r,cx+(bx+nx)*r,cy+(by+ny)*r,ink);
    };
  auto rect=[&](float l,float t,float rr,float bb) {
    line(l,t,rr,t); line(rr,t,rr,bb); line(rr,bb,l,bb); line(l,bb,l,t);
    };
  auto dot=[&](float a,float c,float rad) {fillDisc(p,cx+a*r,cy+c*r,r*rad,ink);};
  auto sword=[&] {
    line(-0.43f,0.45f,0.48f,-0.48f,0.10f);
    line(-0.47f,0.02f,-0.02f,0.47f);
    line(0.08f,-0.48f,0.48f,-0.48f);
    line(0.48f,-0.48f,0.48f,-0.08f);
    };
  if(b==Menu) {
    for(int i=-1;i<=1;++i) line(-0.42f,float(i)*0.27f,0.42f,float(i)*0.27f);
    }
  else if(b==View) {
    rect(-0.40f,-0.22f,0.40f,0.45f);
    line(-0.22f,-0.22f,-0.22f,-0.49f);
    line(-0.22f,-0.49f,0.22f,-0.49f);
    line(0.22f,-0.49f,0.22f,-0.22f);
    line(-0.39f,0.02f,0.39f,0.02f);
    }
  else if(label=="LOG") {
    rect(-0.43f,-0.48f,0.43f,0.48f);
    line(0.f,-0.48f,0.f,0.48f);
    line(-0.31f,-0.17f,-0.11f,-0.17f);
    line(0.11f,0.13f,0.31f,0.13f);
    }
  else if(label=="MAPA") {
    line(-0.55f,-0.32f,-0.18f,-0.49f);
    line(-0.18f,-0.49f,0.18f,-0.30f);
    line(0.18f,-0.30f,0.55f,-0.49f);
    line(0.55f,-0.49f,0.55f,0.32f);
    line(0.55f,0.32f,0.18f,0.49f);
    line(0.18f,0.49f,-0.18f,0.30f);
    line(-0.18f,0.30f,-0.55f,0.49f);
    line(-0.55f,0.49f,-0.55f,-0.32f);
    line(-0.18f,-0.49f,-0.18f,0.30f);
    line(0.18f,-0.30f,0.18f,0.49f);
    }
  else if(b==Y || b==DPadDown || (b==A && armed)) sword();
  else if(b==A) {
    // Interaction: open hand stylized as palm and fingers.
    rect(-0.25f,-0.10f,0.27f,0.38f);
    for(int i=0;i<4;++i) {
      float fx=-0.25f+float(i)*0.17f;
      line(fx,-0.10f,fx,-0.46f+(i==0||i==3?0.12f:0.f),0.065f);
      }
    line(-0.25f,0.14f,-0.47f,-0.08f);
    }
  else if(b==X || b==L3) {
    dot(0.f,-0.40f,0.11f);
    if(b==X) {
      line(0.f,-0.25f,0.f,0.12f);
      line(-0.36f,-0.08f,0.f,-0.20f);
      line(0.f,-0.20f,0.36f,-0.08f);
      line(0.f,0.12f,-0.29f,0.48f);
      line(0.f,0.12f,0.29f,0.48f);
      }
    else {
      line(-0.04f,-0.20f,-0.35f,0.05f);
      line(-0.35f,0.05f,0.20f,0.14f);
      line(0.20f,0.14f,0.44f,0.43f);
      line(-0.20f,0.08f,-0.42f,0.43f);
      }
    }
  else if(b==LT && label=="BLOK") {
    line(-0.42f,-0.42f,0.42f,-0.42f);
    line(-0.42f,-0.42f,-0.31f,0.18f);
    line(0.42f,-0.42f,0.31f,0.18f);
    line(-0.31f,0.18f,0.f,0.52f);
    line(0.31f,0.18f,0.f,0.52f);
    }
  else if(b==LT || b==R3) {
    fillRing(p,cx,cy,r*0.43f,r*0.35f,ink);
    line(-0.60f,0.f,-0.25f,0.f);
    line(0.25f,0.f,0.60f,0.f);
    line(0.f,-0.60f,0.f,-0.25f);
    line(0.f,0.25f,0.f,0.60f);
    dot(0.f,0.f,0.06f);
    }
  else if(b==DPadUp) {
    rect(-0.30f,-0.08f,0.30f,0.44f);
    rect(-0.12f,-0.43f,0.12f,-0.08f);
    line(-0.28f,0.16f,0.28f,0.16f);
    }
  else if(b==DPadLeft || b==DPadRight) {
    const float d=b==DPadLeft?-1.f:1.f;
    line(-0.4f*d,0.f,0.4f*d,0.f);
    line(0.4f*d,0.f,0.04f*d,-0.32f);
    line(0.4f*d,0.f,0.04f*d,0.32f);
    }
  else {
    line(-0.4f,-0.40f,0.4f,0.40f);
    line(-0.4f,0.40f,0.4f,-0.40f);
    }
  }

int PadGlyph::drawLabelled(''')
p=Path("common/ui/touchinput.cpp")
s=p.read_text()
a=s.index('        p.setBrush(Color(0.06f,0.07f,0.09f,0.54f));')
b=s.index('        }',s.index('font.drawText(p,b.x+(b.s-sz.w)/2,b.y+(b.s+sz.h)/2,label);',a))
s=s[:a]+'''        PadGlyph::drawMobile(p,b.glyph,b.x,b.y,b.s,label,ws!=WeaponState::NoWeapon);
'''+s[b:]
# remove unused sizing calculation
s=s.replace('      auto small = Resources::font(Gothic::interfaceScale(this)*0.75f);\n','',1)
p.write_text(s)
print("Performance mode and circular mobile icon controls applied")

# Leave water composition and collision geometry intact; only the view distance
# and render targets change. The 30% mode can use the engine's existing fallback
# if MetalFX cannot create a scaler for that ratio.
edit("common/ui/padglyph.cpp",'''      label(b==LStick ? "L" : "R");''','''#if !defined(__IOS__)
      label(b==LStick ? "L" : "R");
#else
      if(b==RStick)
        label("R");
#endif''')
edit("common/ui/touchinput.cpp",'''        if(b.s<=0 || (b.kind==TAct::Special && !melee))
          continue;''','''        if(b.s<=0 || (b.kind==TAct::Special && !melee) ||
           (b.kind==TAct::Lock && ws==WeaponState::NoWeapon))
          continue;''')
edit("common/ui/touchinput.cpp",'''        if(b.kind==TAct::Special && !melee)
          continue;''','''        if((b.kind==TAct::Special && !melee) || (b.kind==TAct::Lock && !armed))
          continue;''')
print("1.4.0 turbo and ultra profiles applied")
