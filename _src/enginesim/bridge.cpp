// Web bridge for AngeTheGreat's engine-sim (MIT licence, Copyright 2022 AngeTheGreat / Ange Yaghi).
// Replaces the Windows application (graphics, window, DirectSound) with a few plain C functions that a
// web page can call: load an engine script, set throttle / starter / ignition, step one frame and
// read the synthesized audio. Everything runs on one thread.
#include "../engine-sim/scripting/include/compiler.h"
#include "../engine-sim/include/simulator.h"
#include "../engine-sim/include/engine.h"
#include "../engine-sim/include/exhaust_system.h"
#include "../engine-sim/include/impulse_response.h"
#include "../engine-sim/include/units.h"

#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>

static Simulator *g_sim = nullptr;
static Engine *g_engine = nullptr;
static Vehicle *g_vehicle = nullptr;
static Transmission *g_trans = nullptr;
static double g_speed = 0.0, g_target = 0.0, g_clutch = 1.0, g_clutchTarget = 1.0, g_dynoSpeed = 0.0;
static bool g_dynoOn = false, g_dynoHold = false;
static std::string g_name;

// minimal reader for the mono 16-bit PCM .wav impulse responses
static bool readWav(const std::string &file, std::vector<int16_t> &out) {
    FILE *f = std::fopen(file.c_str(), "rb");
    if (!f) return false;
    std::vector<unsigned char> d;
    unsigned char buf[4096];
    size_t n;
    while ((n = std::fread(buf, 1, sizeof buf, f)) > 0) d.insert(d.end(), buf, buf + n);
    std::fclose(f);
    if (d.size() < 12 || std::memcmp(d.data(), "RIFF", 4) || std::memcmp(d.data() + 8, "WAVE", 4)) return false;
    size_t p = 12;
    while (p + 8 <= d.size()) {
        uint32_t len = d[p + 4] | (d[p + 5] << 8) | (d[p + 6] << 16) | ((uint32_t)d[p + 7] << 24);
        if (!std::memcmp(d.data() + p, "data", 4)) {
            size_t cnt = std::min<size_t>(len, d.size() - p - 8) / 2;
            out.resize(cnt);
            std::memcpy(out.data(), d.data() + p + 8, cnt * 2);
            return true;
        }
        p += 8 + len + (len & 1);
    }
    return false;
}

static void unload() {
    if (g_sim) { g_sim->releaseSimulation(); g_sim->destroy(); delete g_sim; g_sim = nullptr; }
    if (g_engine) { g_engine->destroy(); delete g_engine; g_engine = nullptr; }
    delete g_vehicle; g_vehicle = nullptr;
    delete g_trans; g_trans = nullptr;
}

extern "C" {

// returns 0 on success; path is the main .mr file (e.g. "assets/main.mr")
int es_load(const char *path) {
    unload();
    es_script::Compiler compiler;
    compiler.initialize();
    if (!compiler.compile(path)) { compiler.destroy(); return 1; }
    es_script::Compiler::Output out = compiler.execute();
    compiler.destroy();
    g_engine = out.engine; g_vehicle = out.vehicle; g_trans = out.transmission;
    if (!g_engine) return 2;
    g_name = g_engine->getName();
    if (!g_vehicle) {
        Vehicle::Parameters vp;
        vp.mass = units::mass(1597, units::kg); vp.diffRatio = 3.42; vp.tireRadius = units::distance(10, units::inch);
        vp.dragCoefficient = 0.25; vp.crossSectionArea = units::distance(6.0, units::foot) * units::distance(6.0, units::foot);
        vp.rollingResistance = 2000.0;
        g_vehicle = new Vehicle; g_vehicle->initialize(vp);
    }
    if (!g_trans) {
        static const double ratios[] = { 2.97, 2.07, 1.43, 1.00, 0.84, 0.56 };
        Transmission::Parameters tp; tp.GearCount = 6; tp.GearRatios = ratios; tp.MaxClutchTorque = units::torque(1000.0, units::ft_lb);
        g_trans = new Transmission; g_trans->initialize(tp);
    }
    g_sim = g_engine->createSimulator(g_vehicle, g_trans);
    g_engine->calculateDisplacement();
    g_sim->setSimulationFrequency(g_engine->getSimulationFrequency());
    Synthesizer::AudioParameters ap = g_sim->synthesizer().getAudioParameters();
    ap.inputSampleNoise = (float)g_engine->getInitialJitter();
    ap.airNoise = (float)g_engine->getInitialNoise();
    ap.dF_F_mix = (float)g_engine->getInitialHighFrequencyGain();
    ap.levelerTarget = 18000.0f;  // web port: a bit quieter than the desktop app, so peaks do not clip
    g_sim->synthesizer().setAudioParameters(ap);
    for (int i = 0; i < g_engine->getExhaustSystemCount(); ++i) {
        ImpulseResponse *r = g_engine->getExhaustSystem(i)->getImpulseResponse();
        std::vector<int16_t> w;
        if (!readWav(r->getFilename(), w)) { std::printf("missing impulse response %s\n", r->getFilename().c_str()); return 3; }
        g_sim->synthesizer().initializeImpulseResponse(w.data(), (unsigned)w.size(), r->getVolume(), i);
    }
    g_speed = g_target = 0.0; g_clutch = g_clutchTarget = 1.0; g_dynoSpeed = 0.0; g_dynoOn = g_dynoHold = false;
    return 0;
}

void es_set_frequency(int hz) { if (g_sim) g_sim->setSimulationFrequency(hz); }
int es_frequency() { return g_sim ? g_sim->getSimulationFrequency() : 0; }
const char *es_name() { return g_name.c_str(); }
void es_throttle(double t) { g_target = t < 0 ? 0 : t > 1 ? 1 : t; }
void es_starter(int on) { if (g_sim) g_sim->m_starterMotor.m_enabled = on != 0; }
void es_ignition(int on) { if (g_engine) g_engine->getIgnitionModule()->m_enabled = on != 0; }
int es_ignition_on() { return g_engine && g_engine->getIgnitionModule()->m_enabled ? 1 : 0; }
void es_gear(int g) { if (g_trans) g_trans->changeGear(g); }
int es_gear_get() { return g_trans ? g_trans->getGear() : -1; }
int es_gear_count() { return g_trans ? g_trans->getGearCount() : 0; }
void es_clutch(double target) { g_clutchTarget = target < 0 ? 0 : target > 1 ? 1 : target; }
double es_clutch_get() { return g_clutch; }
double es_speed_kmh() { return g_vehicle ? g_vehicle->getSpeed() * 3.6 : 0.0; }
// dyno, as in the desktop app: "on" sweeps the speed up to the redline (power curve); "hold" keeps a fixed speed
void es_dyno(int on) { g_dynoOn = on != 0; if (!g_dynoOn && !g_dynoHold) g_dynoSpeed = 0; }
void es_dyno_hold(int on, double rpm) { g_dynoHold = on != 0; if (g_dynoHold) g_dynoSpeed = units::rpm(rpm); }
int es_dyno_on() { return g_dynoOn ? 1 : 0; }
double es_dyno_rpm() { return units::toRpm(g_dynoSpeed); }

// one display frame: physics for dt seconds, then turn the new samples into sound. Returns physics steps done.
int es_frame(double dt) {
    if (!g_sim || !g_engine) return 0;
    g_speed = g_target * 0.5 + g_speed * 0.5;
    g_engine->setSpeedControl(g_speed);
    // dyno (same rules as the desktop app)
    if (g_dynoOn && !g_dynoHold) {
        if (g_sim->getFilteredDynoTorque() > units::torque(1.0, units::ft_lb)) g_dynoSpeed += units::rpm(500) * dt;
        else g_dynoSpeed *= 1 / (1 + dt);
        if (g_dynoSpeed > g_engine->getRedline()) { g_dynoOn = false; g_dynoSpeed = 0; }
    } else if (!g_dynoOn && !g_dynoHold) g_dynoSpeed = 0;
    if (g_dynoSpeed < g_engine->getDynoMinSpeed()) g_dynoSpeed = g_engine->getDynoMinSpeed();
    if (g_dynoSpeed > g_engine->getDynoMaxSpeed()) g_dynoSpeed = g_engine->getDynoMaxSpeed();
    g_sim->m_dyno.m_enabled = g_dynoOn || g_dynoHold;
    g_sim->m_dyno.m_hold = g_dynoHold;
    g_sim->m_dyno.m_rotationSpeed = g_dynoSpeed;
    // clutch
    { const double rc = 0.001, k = dt / (dt + rc); g_clutch = g_clutch * (1 - k) + g_clutchTarget * k; g_trans->setClutchPressure(g_clutch); }
    g_sim->startFrame(dt);
    while (g_sim->simulateStep()) {}
    g_sim->endFrame();
    g_sim->synthesizer().renderAudioNonblocking();
    return g_sim->getFrameIterationCount();
}

int es_read_audio(int n, int16_t *buf) { return g_sim ? g_sim->readAudioOutput(n, buf) : 0; }
double es_rpm() { return g_engine ? g_engine->getRpm() : 0.0; }
double es_manifold_kpa() { return g_engine ? g_engine->getManifoldPressure() / 1000.0 : 0.0; }
double es_torque_nm() { return g_sim ? units::convert(g_sim->getFilteredDynoTorque(), units::N * units::m) : 0.0; }
double es_power_kw() { return g_sim ? g_sim->getDynoPower() / 1000.0 : 0.0; }
double es_redline() { return g_engine ? units::toRpm(g_engine->getRedline()) : 0.0; }
int es_cylinders() { return g_engine ? g_engine->getCylinderCount() : 0; }
double es_displacement_l() { return g_engine ? g_engine->getDisplacement() / units::L : 0.0; }
double es_latency() { return g_sim ? g_sim->getSynthesizerInputLatency() : 0.0; }

} // extern "C"

#ifndef __EMSCRIPTEN__
// native test: start the engine, rev it, write 8 s of sound to out.wav
int main(int argc, char **argv) {
    int rc = es_load(argc > 1 ? argv[1] : "assets/main.mr");
    std::printf("load=%d engine=%s cyl=%d disp=%.2fL redline=%.0f\n", rc, es_name(), es_cylinders(), es_displacement_l(), es_redline());
    if (rc) return rc;
    if (argc > 3) es_set_frequency(atoi(argv[3]));
    std::printf("frequency %d\n", es_frequency());
    std::vector<int16_t> all; int16_t buf[4096];
    es_ignition(1); es_starter(1);
    const double dt = 1.0 / 60;
    for (int f = 0; f < 60 * 8; ++f) {
        double t = f * dt;
        if (t > 1.5) es_starter(0);
        es_throttle(t > 3 && t < 5 ? 0.8 : t > 6 && t < 6.6 ? 1.0 : 0.02);
        es_frame(dt);
        int got;
        while ((got = es_read_audio(4096, buf)) > 0) all.insert(all.end(), buf, buf + got);
        if (f % 30 == 0) std::printf("t=%.1fs rpm=%.0f map=%.0fkPa samples=%zu\n", t, es_rpm(), es_manifold_kpa(), all.size());
    }
    FILE *o = std::fopen(argc > 2 ? argv[2] : "out.wav", "wb");
    uint32_t dlen = all.size() * 2, rlen = 36 + dlen, sr = 44100, br = sr * 2; uint16_t one = 1, bits = 16, ba = 2; uint32_t fmtlen = 16;
    std::fwrite("RIFF", 1, 4, o); std::fwrite(&rlen, 4, 1, o); std::fwrite("WAVEfmt ", 1, 8, o); std::fwrite(&fmtlen, 4, 1, o);
    std::fwrite(&one, 2, 1, o); std::fwrite(&one, 2, 1, o); std::fwrite(&sr, 4, 1, o); std::fwrite(&br, 4, 1, o); std::fwrite(&ba, 2, 1, o); std::fwrite(&bits, 2, 1, o);
    std::fwrite("data", 1, 4, o); std::fwrite(&dlen, 4, 1, o); std::fwrite(all.data(), 2, all.size(), o); std::fclose(o);
    return 0;
}
#endif
