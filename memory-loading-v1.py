#!/usr/bin/env python3
"""1.4.1: release parsed world mesh before loading object assets; stage telemetry."""
from pathlib import Path
import json

p = Path("common/world/world.cpp")
s = p.read_text()
changes = json.loads(r'''[["#include \"resources.h\"","#include \"resources.h\"\n#if defined(__IOS__) && defined(OPENGOTHIC_PERF_DIAGNOSTICS)\n#include \"utils/memoryinfo.h\"\n#endif"],["    auto& worldMesh = world.world_mesh;","    auto& worldMesh = world.world_mesh;\n#if defined(__IOS__) && defined(OPENGOTHIC_PERF_DIAGNOSTICS)\n    const auto reportLoadMemory = [](const char* stage) {\n      const auto mem = MemoryInfo::snapshot();\n      Tempest::Log::i(\"[ios-load] \",stage,\" footprint_MiB=\",mem.footprintBytes/1048576u,\n                      \" available_MiB=\",mem.availableBytes/1048576u);\n      };\n    reportLoadMemory(\"zen_parsed\");\n#endif"],["    loadProgress(60);","    loadProgress(60);\n#if defined(__IOS__) && defined(OPENGOTHIC_PERF_DIAGNOSTICS)\n    reportLoadMemory(\"render_mesh_ready\");\n#endif"],["    wdynamic = std::unique_ptr<DynamicWorld>(new DynamicWorld(this,worldMesh));\n#else","    wdynamic = std::unique_ptr<DynamicWorld>(new DynamicWorld(this,worldMesh));\n#if defined(OPENGOTHIC_PERF_DIAGNOSTICS)\n    reportLoadMemory(\"collision_ready\");\n#endif\n    // Both render and physics constructors now own their derived data.\n    // Release the original Zen mesh before allocating object assets.\n    worldMesh = zenkit::Mesh{};\n#if defined(OPENGOTHIC_PERF_DIAGNOSTICS)\n    reportLoadMemory(\"source_mesh_released\");\n#endif\n#else"],["    wmatrix->buildIndex();\n    loadProgress(100);","    wmatrix->buildIndex();\n#if defined(__IOS__) && defined(OPENGOTHIC_PERF_DIAGNOSTICS)\n    reportLoadMemory(\"world_objects_ready\");\n#endif\n    loadProgress(100);"]]''')
for old, new in changes:
    if s.count(old) != 1:
        raise RuntimeError(f"{p}: missing or ambiguous anchor {old!r}")
    s = s.replace(old, new, 1)
p.write_text(s)
print("1.4.1 world loading memory changes applied")
