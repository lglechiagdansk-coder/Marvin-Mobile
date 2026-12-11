#!/usr/bin/env python3
"""Independent mobile-friendly touch layout and conservative iOS performance profile."""
from pathlib import Path

def edit(path, old, new):
    p = Path(path)
    s = p.read_text()
    if s.count(old) != 1:
        raise RuntimeError(f"{path}: expected exactly one matching source anchor, found {s.count(old)}")
    p.write_text(s.replace(old, new, 1))

p=Path("common/ui/touchinput.cpp")
s=p.read_text()
a=s.index("  const auto cb = touchBounds(W,H);", s.index("TouchInput::WorldLayout TouchInput::worldLayout() const"))
b=s.index("#else",a)
s=s[:a]+'''  const auto cb = touchBounds(W,H);
  const int cw = std::max(1,cb.right-cb.left);
  const int ch = std::max(1,cb.bottom-cb.top);
  const int s = std::max(24,ch/9);
  const int m = std::max(6,ch/40);
  const int step = s+m;
  const int right = cb.right-m-s;
  const int bottom = cb.bottom-m-s;
  const int top = cb.top+m;
  const int stick = std::min(ch/3,cw/4);
  namespace G = PadGlyph;
  using K = TAct;
  return {{{
    {right, bottom, s, G::A, K::Interact, A::ActionGeneric},
    {right-step, bottom, s, G::X, K::Key, A::Jump},
    {right, bottom-step, s, G::Y, K::Key, A::Weapon},
    {right-step, bottom-step, s, G::LT, K::Lt, A::PadAim},
    {right, bottom-2*step, s, G::R3, K::Lock, A::ActionGeneric},
    {cb.left+m, bottom-stick-m, s, G::L3, K::Key, A::Sneak},
    {cb.left+m, top, s, G::View, K::SystemView, A::Inventory},
    {cb.left+m+step, top, s, G::DPadLeft, K::JournalOrFocus, A::Idle},
    {cb.left+m+2*step, top, s, G::DPadRight, K::MapOrFocus, A::Idle},
    {right, top, s, G::Menu, K::SystemMenu, A::Escape},
    {right-step, top, s, G::DPadDown, K::WeaponsRing, A::Idle},
    {right-2*step, top, s, G::DPadUp, K::ItemRing, A::Idle},
    {right-2*step, bottom, s, G::B, K::Special, A::PadSpecial},
    {0,0,0,G::A,K::Key,A::Idle},
    {0,0,0,G::A,K::Key,A::Idle},
    {0,0,0,G::A,K::Key,A::Idle}
  }},
  {cb.left+m,cb.bottom-m-stick,stick,stick},
  {cb.left+cw/2,cb.top+step+m,cw-cw/2,ch-step-m}};
''' +s[b:]
p.write_text(s)

edit("common/ui/touchinput.cpp",'''      PadGlyph::drawTouch(p,fnt,PadGlyph::LStick,wl.move.x,wl.move.y,wl.move.w,0.26f);
      PadGlyph::drawTouch(p,fnt,PadGlyph::RStick,wl.look.x,wl.look.y,wl.look.w,0.26f);
      for(auto& b:wl.buttons)
        PadGlyph::drawTouch(p,fnt,b.glyph,b.x,b.y,b.s,0.27f);''','''      PadGlyph::drawTouch(p,fnt,PadGlyph::LStick,wl.move.x,wl.move.y,wl.move.w,0.72f);
      const auto* hero = Gothic::inst().player();
      const auto ws = hero ? hero->weaponState() : WeaponState::NoWeapon;
      const bool melee = ws==WeaponState::Fist || ws==WeaponState::W1H || ws==WeaponState::W2H;
      const bool ranged = ws==WeaponState::Bow || ws==WeaponState::CBow;
      auto small = Resources::font(Gothic::interfaceScale(this)*0.75f);
      for(const auto& b:wl.buttons) {
        if(b.s<=0 || (b.kind==TAct::Special && !melee))
          continue;
        const char* label = "";
        switch(b.kind) {
          case TAct::Interact: label = ws==WeaponState::NoWeapon ? "AKCJA" : "ATAK"; break;
          case TAct::Key: label = b.act==A::Jump ? "SKOK" : b.act==A::Weapon ? "BRON" : "SKRAD"; break;
          case TAct::Lt: label = ranged ? "CELUJ" : melee ? "BLOK" : "LUK"; break;
          case TAct::Lock: label = "CEL"; break;
          case TAct::SystemView: label = "TORBA"; break;
          case TAct::SystemMenu: label = "MENU"; break;
          case TAct::JournalOrFocus: label = ctrl.isTargetLocked() ? "< CEL" : "LOG"; break;
          case TAct::MapOrFocus: label = ctrl.isTargetLocked() ? "CEL >" : "MAPA"; break;
          case TAct::WeaponsRing: label = "BRONIE"; break;
          case TAct::ItemRing: label = "ITEM"; break;
          case TAct::Special: label = "SPEC"; break;
          default: break;
          }
        p.setBrush(Color(0.06f,0.07f,0.09f,0.54f));
        p.drawRect(b.x,b.y,b.s,b.s);
        p.setBrush(Color(0.85f,0.80f,0.63f,0.75f));
        const int edge=std::max(1,b.s/40);
        p.drawRect(b.x,b.y,b.s,edge);
        p.drawRect(b.x,b.y+b.s-edge,b.s,edge);
        p.drawRect(b.x,b.y,edge,b.s);
        p.drawRect(b.x+b.s-edge,b.y,edge,b.s);
        auto font = small;
        auto sz = font.textSize(label);
        if(sz.w>b.s-4) {
          font.setScale(Gothic::interfaceScale(this)*0.5f);
          sz=font.textSize(label);
          }
        font.drawText(p,b.x+(b.s-sz.w)/2,b.y+(b.s+sz.h)/2,label);
        }''')

edit("common/ui/touchinput.cpp",'''          case TAct::Interact:
            if(!armed)
              holdAction(A::ActionGeneric);
            return;''','''          case TAct::Interact:
#if defined(__IOS__)
            holdAction(armed ? A::PadAttack : A::ActionGeneric);
#else
            if(!armed)
              holdAction(A::ActionGeneric);
#endif
            return;''')

edit("common/ui/touchinput.cpp",'''      if(pos.x>=b.x && pos.x<b.x+b.s && pos.y>=b.y && pos.y<b.y+b.s) {
        switch(b.kind) {''','''      if(pos.x>=b.x && pos.x<b.x+b.s && pos.y>=b.y && pos.y<b.y+b.s) {
#if defined(__IOS__)
        if(b.kind==TAct::Special && !melee)
          continue;
#endif
        switch(b.kind) {''')

edit("common/ui/touchinput.cpp",'''  if(id==lookId) {
    if(analogTouch && !discreteStick) {''','''  if(id==lookId) {
#if defined(__IOS__)
    const Point delta = pos-lookLast;
    lookLast = pos;
    if(auto* camera = Gothic::inst().camera()) {
      if(!camera->isCutscene() && !Gothic::inst().isPause()) {
        const float sensitivity = 180.f/float(std::max(1,h())) * (lookSensitivity/0.20f);
        const float yaw = -float(delta.x)*sensitivity;
        const float pitch = -float(delta.y)*sensitivity*0.6f*(invertY ? -1.f : 1.f);
        camera->onRotateMouse(PointF(-pitch,yaw));
        if(!camera->isFree() && !ctrl.directionalMovement())
          ctrl.onRotateMouse(yaw,pitch);
        }
      }
    return;
#endif
    if(analogTouch && !discreteStick) {''')

# Tap a visible, enabled scripted menu entry directly. Keep D-pad fallback for
# sliders, modal quest screens, inventory and scripted special widgets.
edit("common/ui/gamemenu.h","    void onKeyboard(KeyCodec::Action k);",'''    void onKeyboard(KeyCodec::Action k);
#if defined(__IOS__)
    bool touchSelect(const Tempest::Point& pos);
#endif''')
edit("common/ui/gamemenu.cpp","void GameMenu::onKeyboard(KeyCodec::Action key) {",'''#if defined(__IOS__)
bool GameMenu::touchSelect(const Tempest::Point& pos) {
  if(!menu || hasModalDialog())
    return false;
  int best=-1, distance=0;
  for(uint32_t i=0;i<zenkit::IMenu::item_count;++i) {
    const auto& it=hItems[i];
    if(!it.visible || it.name.empty() || !isSelectable(it.handle) || !isEnabled(it.handle))
      continue;
    const auto& item=*it.handle;
    const int dx=item.dim_x!=-1 ? item.dim_x : 8192;
    const int dy=item.dim_y!=-1 ? item.dim_y : 750;
    const int x=int(float(w()*item.pos_x)/scriptDiv);
    const int y=int(float(h()*item.pos_y)/scriptDiv);
    const int ww=int(float(w()*dx)/scriptDiv);
    const int hh=std::max(getTextFont(it).pixelSize(),int(float(h()*dy)/scriptDiv));
    if(pos.x<x || pos.x>=x+ww || pos.y<y || pos.y>=y+hh)
      continue;
    const int d=std::abs(pos.y-(y+hh/2));
    if(best<0 || d<distance) {
      best=int(i);
      distance=d;
      }
    }
  if(best<0)
    return false;
  setSelection(best,1);
  if(auto* sel=selectedItem()) {
    updateSavThumb(*sel);
    update();
    if(sel->handle->type==zenkit::MenuItemType::TEXT)
      onKeyboard(KeyCodec::ActionGeneric);
    }
  return true;
  }
#endif

void GameMenu::onKeyboard(KeyCodec::Action key) {''')
edit("common/ui/menuroot.h","    bool hasVersionLine() const;",'''    bool hasVersionLine() const;
#if defined(__IOS__)
    bool touchSelect(const Tempest::Point& pos);
#endif''')
edit("common/ui/menuroot.cpp","void MenuRoot::mouseDownEvent(MouseEvent& event) {",'''#if defined(__IOS__)
bool MenuRoot::touchSelect(const Tempest::Point& pos) {
  if(current==nullptr)
    return false;
  return current->touchSelect(Point(pos.x-current->x(),pos.y-current->y()));
  }
#endif

void MenuRoot::mouseDownEvent(MouseEvent& event) {''')
edit("common/mainwindow.h","    PadCtx padContext() const;                 // which context the pad routes to",'''    PadCtx padContext() const;                 // which context the pad routes to
#if defined(__IOS__)
    bool padTapMenu(const Tempest::Point& pos) {
      return rootMenu.touchSelect(Tempest::Point(pos.x-rootMenu.x(),pos.y-rootMenu.y()));
      }
#endif''')
edit("common/ui/touchinput.cpp",'''  if(ctx==PadCtx::Menu || ctx==PadCtx::Inventory) {
    tap(menuLayout());
    return;
    }''','''  if(ctx==PadCtx::Menu || ctx==PadCtx::Inventory) {
    if(tap(menuLayout()))
      return;
#if defined(__IOS__)
    if(ctx==PadCtx::Menu)
      owner.padTapMenu(pos);
#endif
    return;
    }''')

# Apply once to fresh installs and existing version-4 Documents/Gothic.ini.
edit("common/gothic.cpp","constexpr int iosProfileVersion = 4;","constexpr int iosProfileVersion = 5;")
edit("common/gothic.cpp",'''  if(iosProfileChanged) {
    iniFile->set("INTERNAL", "iosProfileVersion", iosProfileVersion);''','''  if(oldIosProfileVersion<5) {
    iniFile->set("INTERNAL", "vidResIndex", 2);
    iniFile->set("ENGINE", "zMaxFps", 30);
    iniFile->set("ENGINE", "shadowResolution", 256);
    iniFile->set("ENGINE", "zCloudShadowScale", 0);
    iniFile->set("ENGINE", "zEnvMappingEnabled", 0);
    iniFile->set("RENDERER_D3D", "zFogRadial", 0);
    iniFile->set("GAME", "showFpsCounter", 1);
    iniFile->set("GAMEPAD", "directionalMovement", 1);
    iosProfileChanged = true;
    }
  if(iosProfileChanged) {
    iniFile->set("INTERNAL", "iosProfileVersion", iosProfileVersion);''')
print("Mobile touch and performance profile applied")
