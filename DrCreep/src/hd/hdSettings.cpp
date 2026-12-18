/*
 *  The Castles of Dr. Creep - HD settings (see hdSettings.h)
 */

#include "hdSettings.h"
#include <fstream>
#include <sstream>
#include <string>

extern const char *gSavePath;

sHDSettings &sHDSettings::get() {
    static sHDSettings s;
    return s;
}

static std::string settingsFile() {
    return std::string(gSavePath) + "settings.txt";
}

void sHDSettings::load() {
    std::ifstream f(settingsFile());
    std::string line;
    while (std::getline(f, line)) {
        std::istringstream ss(line);
        std::string k; int v = 0;
        if (!(ss >> k >> v)) continue;
        if (k == "gpu") gpu = v != 0;
        else if (k == "safe_entry") safeEntry = v != 0;
        else if (k == "easy") easy = v != 0;
        else if (k == "map_hints") mapHints = v != 0;
        else if (k == "lang") lang = (v >= 0 && v < 2) ? v : 0;
    }
}

void sHDSettings::save() const {
    std::ofstream f(settingsFile());
    if (!f) return;
    f << "gpu " << (gpu ? 1 : 0) << "\n"
      << "safe_entry " << (safeEntry ? 1 : 0) << "\n"
      << "easy " << (easy ? 1 : 0) << "\n"
      << "map_hints " << (mapHints ? 1 : 0) << "\n"
      << "lang " << lang << "\n";
}
