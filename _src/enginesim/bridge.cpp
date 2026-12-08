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
#include "../engine-sim/include/cylinder_bank.h"
#include "../engine-sim/include/cylinder_head.h"
#include "../engine-sim/include/piston.h"
#include "../engine-sim/include/connecting_rod.h"
#include "../engine-sim/include/crankshaft.h"
#include "../engine-sim/include/combustion_chamber.h"
#include "../engine-sim/include/ignition_module.h"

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

// Fast measurements of cylinder 1, taken every 2nd physics step like the desktop app's oscilloscopes
// (OscilloscopeCluster::sample). 8 numbers per sample: cycle angle (0..4π), cylinder pressure (Pa), volume (m³),
// exhaust flow, intake flow (mol/s), exhaust valve lift, intake valve lift (m), total exhaust flow (mol/s).
static std::vector<double> g_scope, g_scopeOut;
static std::vector<int> g_fires, g_firesOut;   // cylinders (1-based) in the order they lit, every step
static std::vector<char> g_litPrev;
static void sampleFires() {
    const int n = g_engine->getCylinderCount();
    if ((int)g_litPrev.size() != n) g_litPrev.assign(n, 0);
    for (int i = 0; i < n; ++i) {
        const bool lit = g_engine->getChamber(i)->isLit();
        if (lit && !g_litPrev[i]) {
            Piston *p = g_engine->getChamber(i)->getPiston(); int idx = 0;
            for (int k = 0; k < n; ++k) if (g_engine->getPiston(k) == p) idx = k;
            if (g_fires.size() < 4096) g_fires.push_back(idx + 1);
        }
        g_litPrev[i] = lit;
    }
}
static void sampleScope() {
    if (g_sim->getCurrentIteration() % 2 != 0) return;
    CombustionChamber *c = g_engine->getChamber(0);
    double a = g_engine->getCrankshaft(0)->getCycleAngle();
    if (!g_engine->isSpinningCw()) a = 4 * constants::pi - a;
    const double dt = g_sim->getTimestep();
    const int cyl = c->getPiston()->getCylinderIndex();
    double v[8] = { a, c->m_system.pressure() + c->m_system.dynamicPressure(-1.0, 0.0), c->getVolume(),
        c->getLastTimestepExhaustFlow() / dt, c->getLastTimestepIntakeFlow() / dt,
        c->getCylinderHead()->exhaustValveLift(cyl), c->getCylinderHead()->intakeValveLift(cyl), g_sim->getTotalExhaustFlow() / dt };
    if (g_scope.size() < 8 * 6000) g_scope.insert(g_scope.end(), v, v + 8);
}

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
    // the script compiler keeps its output in a static object: clear it, or an engine script without its own car would
    // get the previous engine's (already deleted) car and gearbox
    { es_script::Compiler::Output *o = es_script::Compiler::output(); o->engine = nullptr; o->vehicle = nullptr; o->transmission = nullptr; }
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
    g_scope.clear(); g_fires.clear(); g_litPrev.clear();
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
    while (g_sim->simulateStep()) { sampleScope(); sampleFires(); }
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


// Everything the page needs to draw the engine, in one array of numbers (metres, radians, Pa, K).
// [0] banks, [1] pistons, [2] crankshafts, [3] 1 if it turns clockwise, then
// banks    x10: x, y, dx, dy, bore, deck height, chamber height, display depth, angle, flip display
// pistons  x22: bank, cylinder in bank, layer, piston x, y, angle, compression height, wrist pin (local),
//               rod big-end x, y, little-end x, y, rod half-width, crank index, lit (0/1), intake lift, exhaust lift,
//               cylinder pressure, temperature, slave (1 if rod hangs on a master rod), journal x, y
// cranks    x5: x, y, angle, throw, journal count
static std::vector<double> g_geom;
const double *es_geom() {
    g_geom.clear();
    if (!g_engine) { g_geom.assign(4, 0.0); return g_geom.data(); }
    Engine *e = g_engine;
    g_geom.push_back(e->getCylinderBankCount()); g_geom.push_back(e->getCylinderCount());
    g_geom.push_back(e->getCrankshaftCount()); g_geom.push_back(e->isSpinningCw() ? 1 : 0);
    for (int b = 0; b < e->getCylinderBankCount(); ++b) {
        CylinderBank *bk = e->getCylinderBank(b); CylinderHead *hd = e->getHead(b);
        const double area = constants::pi * bk->getBore() * bk->getBore() / 4.0;
        double v[10] = { bk->getX(), bk->getY(), bk->getDx(), bk->getDy(), bk->getBore(), bk->getDeckHeight(),
            hd->getCombustionChamberVolume() / area, bk->getDisplayDepth(), bk->getAngle(), hd->getFlipDisplay() ? 1.0 : 0.0 };
        g_geom.insert(g_geom.end(), v, v + 10);
    }
    for (int i = 0; i < e->getCylinderCount(); ++i) {
        Piston *p = e->getPiston(i); ConnectingRod *r = p->getRod(); CylinderBank *bk = p->getCylinderBank();
        CylinderHead *hd = e->getHead(bk->getIndex());
        CombustionChamber *ch = nullptr;
        for (int k = 0; k < e->getCylinderCount(); ++k) if (e->getChamber(k)->getPiston() == p) { ch = e->getChamber(k); break; }
        double bx, by, lx, ly, jx = 0, jy = 0;
        r->m_body.localToWorld(0, r->getBigEndLocal(), &bx, &by);
        r->m_body.localToWorld(0, r->getLittleEndLocal(), &lx, &ly);
        int crank = 0;
        for (int k = 0; k < e->getCrankshaftCount(); ++k) if (e->getCrankshaft(k) == r->getCrankshaft()) crank = k;
        const bool slave = r->getMasterRod() != nullptr;
        if (slave) {   // radial engines: the slave rod hangs on a pin of the master rod
            ConnectingRod *m = r->getMasterRod();
            for (int k = 0; k < m->getRodJournalCount(); ++k) { double ax, ay; m->getRodJournalPositionGlobal(k, &ax, &ay);
                if (std::hypot(ax - bx, ay - by) < 1e-3 || k == 0) { jx = ax; jy = ay; } }
        }
        double v[22] = { (double)bk->getIndex(), (double)p->getCylinderIndex(), (double)r->getLayer(),
            p->m_body.p_x, p->m_body.p_y, p->m_body.theta, p->getCompressionHeight(), p->getWristPinLocation(),
            bx, by, lx, ly, r->getCrankshaft()->getThrow() * 0.25, (double)crank, ch && ch->isLit() ? 1.0 : 0.0,
            hd->intakeValveLift(p->getCylinderIndex()), hd->exhaustValveLift(p->getCylinderIndex()),
            ch ? ch->m_system.pressure() : 101325.0, ch ? ch->m_system.temperature() : 300.0, slave ? 1.0 : 0.0, jx, jy };
        g_geom.insert(g_geom.end(), v, v + 22);
    }
    for (int k = 0; k < e->getCrankshaftCount(); ++k) {
        Crankshaft *c = e->getCrankshaft(k);
        double v[5] = { c->m_body.p_x, c->m_body.p_y, c->m_body.theta, c->getThrow(), (double)c->getRodJournalCount() };
        g_geom.insert(g_geom.end(), v, v + 5);
    }
    return g_geom.data();
}
int es_geom_size() { return (int)g_geom.size(); }
// hands over the samples collected since the last call (see sampleScope)
const double *es_scope() { g_scopeOut.swap(g_scope); g_scope.clear(); return g_scopeOut.data(); }
int es_scope_size() { return (int)g_scopeOut.size(); }
const int *es_fires() { g_firesOut.swap(g_fires); g_fires.clear(); return g_firesOut.data(); }
int es_fires_size() { return (int)g_firesOut.size(); }
double es_afr() { return g_engine ? g_engine->getIntakeAfr() : 0.0; }
double es_o2() { return g_engine ? g_engine->getExhaustO2() : 0.0; }
double es_fuel_l() { return g_engine ? g_engine->getTotalVolumeFuelConsumed() / units::L : 0.0; }
void es_fuel_reset() { if (g_engine) g_engine->resetFuelConsumption(); }
double es_timing_deg() { return g_engine ? g_engine->getIgnitionModule()->getTimingAdvance() * 180.0 / constants::pi : 0.0; }
double es_cycle_angle() { return g_engine ? g_engine->getCrankshaft(0)->getCycleAngle() : 0.0; }
double es_crank_journal_angle(int crank, int j) { return g_engine ? g_engine->getCrankshaft(crank)->getRodJournalAngle(j) : 0.0; }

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
