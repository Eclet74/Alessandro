/*
 *  The Castles of Dr. Creep - HD settings
 *  ---------------------------------------
 *  (0.72.0) Options of the HD edition chosen in the options menu (F1 on the title), kept
 *  between sessions in data/save/settings.txt (one "name value" per line).
 */

#ifndef HD_SETTINGS_H
#define HD_SETTINGS_H

struct sHDSettings {
    bool gpu = true;            // compose the room backdrop on the graphics card (if it has one)
    bool gpuAvailable = false;  // set at start-up: the window has a hardware renderer
    bool safeEntry = false;     // a moment of safety when a player comes into a room
    bool easy = false;          // monsters and ray guns slower, more lives
    bool mapHints = false;      // the map marks the rooms where keys are still waiting
    int  lang = 0;              // (0.77.0) language of the texts: 0 English, 1 Italian (hdLang)

    static sHDSettings &get();
    void load();
    void save() const;
    bool gpuOn() const { return gpu && gpuAvailable; }
};

#endif
