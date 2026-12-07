/*
 *  CreepAssets - estrattore degli asset grafici di "The Castles of Dr. Creep" (C64)
 *  ---------------------------------------------------------------------------
 *  Legge l'immagine disco originale (.D64) ed esporta in PNG:
 *    - tutte le immagini della tabella grafica del file OBJECT (sprite, oggetti, tile)
 *    - la schermata del titolo (file "PIC A TITLE")
 *    - il set di caratteri C64 (char.rom), se presente
 *    - la palette C64 usata dal motore (GIMP .gpl, JSON, PNG)
 *  oltre a un indice CSV e a una pagina HTML di anteprima.
 *
 *  Il formato dei dati e' ricavato dal codice del motore (src/creep.cpp):
 *    - OBJECT viene caricato all'indirizzo $0800 (i primi 2 byte sono l'indirizzo di caricamento)
 *    - a $603B c'e' una tabella di puntatori little-endian, uno per ID grafico
 *    - ogni immagine: [larghezza in byte][altezza in righe][flag] + larghezza*altezza byte di pixel
 *      * immagini "bitmap" (cCreep::screenDraw): seguono 2 blocchi colore di larghezza*righe_cella
 *        byte: memoria schermo (nibble alto = colore 01, basso = colore 10) e color RAM (colore 11)
 *      * sprite (cCreep::hw_SpritePrepare): flag = colore (bit 0-3), multicolor 0x10,
 *        priorita' 0x20, doppia altezza 0x40, doppia larghezza 0x80; multicolor fissi $0A e $0D
 *
 *  Uso:  CreepAssets.exe [file.d64] [cartella_uscita] [colore_stanza 0-15]
 *        senza argomenti cerca un .d64 nella cartella corrente e in "data".
 *
 *  Licenza: GPL v3 (come il motore DrCreep). stb_image_write.h: pubblico dominio.
 */

#define STB_IMAGE_WRITE_IMPLEMENTATION
#include "stb_image_write.h"

#include <cstdio>
#include <cstdint>
#include <cstring>
#include <cstdlib>
#include <string>
#include <vector>
#include <map>
#include <set>
#include <algorithm>
#include <fstream>
#include <sstream>
#include <iostream>
#include <filesystem>

namespace fs = std::filesystem;
typedef uint8_t byte;

// Palette identica a src/graphics/screenSurface.cpp
static const byte C64PAL[16][3] = {
    {0x00,0x00,0x00},{0xFF,0xFF,0xFF},{0x68,0x37,0x2b},{0x70,0xa4,0xb2},
    {0x6f,0x3d,0x86},{0x58,0x8d,0x43},{0x35,0x28,0x79},{0xb8,0xc7,0x6f},
    {0x6f,0x4f,0x25},{0x43,0x39,0x00},{0x9a,0x67,0x59},{0x44,0x44,0x44},
    {0x6c,0x6c,0x6c},{0x9a,0xd2,0x84},{0x6c,0x5e,0xb5},{0x95,0x95,0x95}};
static const char *C64NAMES[16] = {
    "Black","White","Red","Cyan","Purple","Green","Blue","Yellow",
    "Orange","Brown","Light Red","Dark Grey","Grey","Light Green","Light Blue","Light Grey"};

static const int SPRITE_MC0 = 0x0A;   // vic-ii/sprite.cpp: _multiColor0
static const int SPRITE_MC1 = 0x0D;   // vic-ii/sprite.cpp: _multiColor1
static const int TABLE_ADDR = 0x603B;

// ---------------------------------------------------------------------------
// Immagine RGBA
// ---------------------------------------------------------------------------
struct Image {
    int w = 0, h = 0;
    std::vector<byte> px;   // RGBA
    Image() {}
    Image(int W, int H) : w(W), h(H), px((size_t)W * H * 4, 0) {}
    void set(int x, int y, int c64color) {
        if (x < 0 || y < 0 || x >= w || y >= h) return;
        byte *p = &px[((size_t)y * w + x) * 4];
        p[0] = C64PAL[c64color & 15][0]; p[1] = C64PAL[c64color & 15][1];
        p[2] = C64PAL[c64color & 15][2]; p[3] = 255;
    }
    void setRGB(int x, int y, byte r, byte g, byte b, byte a = 255) {
        byte *p = &px[((size_t)y * w + x) * 4];
        p[0] = r; p[1] = g; p[2] = b; p[3] = a;
    }
    Image scaled(int s) const {
        Image o(w * s, h * s);
        for (int y = 0; y < o.h; ++y)
            for (int x = 0; x < o.w; ++x)
                memcpy(&o.px[((size_t)y * o.w + x) * 4], &px[((size_t)(y / s) * w + x / s) * 4], 4);
        return o;
    }
    bool save(const fs::path &p) const {
        fs::create_directories(p.parent_path());
        return stbi_write_png(p.string().c_str(), w, h, 4, px.data(), w * 4) != 0;
    }
};

// ---------------------------------------------------------------------------
// Lettura D64
// ---------------------------------------------------------------------------
struct D64File { std::string name; int type; int track, sector; int blocks; };

class D64 {
public:
    std::vector<byte> data;
    bool load(const fs::path &p) {
        std::ifstream f(p, std::ios::binary);
        if (!f) return false;
        data.assign(std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>());
        return data.size() >= 174848;
    }
    static int sectorsInTrack(int t) { return t <= 17 ? 21 : t <= 24 ? 19 : t <= 30 ? 18 : 17; }
    const byte *sector(int t, int s) const {
        if (t < 1 || t > 40 || s < 0 || s >= sectorsInTrack(t)) return nullptr;
        size_t off = 0;
        for (int i = 1; i < t; ++i) off += sectorsInTrack(i) * 256;
        off += (size_t)s * 256;
        if (off + 256 > data.size()) return nullptr;
        return &data[off];
    }
    std::vector<D64File> directory() const {
        std::vector<D64File> out;
        int t = 18, s = 1, guard = 0;
        while (t != 0 && guard++ < 40) {
            const byte *sec = sector(t, s);
            if (!sec) break;
            for (int e = 0; e < 8; ++e) {
                const byte *ent = sec + e * 32;
                if ((ent[2] & 0x07) == 0) continue;   // voce vuota / cancellata
                D64File f;
                f.type = ent[2]; f.track = ent[3]; f.sector = ent[4];
                for (int i = 0; i < 16 && ent[5 + i] != 0xA0; ++i) f.name += (char)ent[5 + i];
                f.blocks = ent[30] | (ent[31] << 8);
                out.push_back(f);
            }
            t = sec[0]; s = sec[1];
        }
        return out;
    }
    std::vector<byte> read(const D64File &f) const {
        std::vector<byte> out;
        int t = f.track, s = f.sector, guard = 0;
        while (t != 0 && guard++ < 800) {
            const byte *sec = sector(t, s);
            if (!sec) break;
            int nt = sec[0], ns = sec[1];
            int last = nt == 0 ? ns : 255;
            for (int i = 2; i <= last; ++i) out.push_back(sec[i]);
            t = nt; s = ns;
        }
        return out;
    }
    const D64File *find(const std::string &name, const std::vector<D64File> &dir) const {
        for (auto &f : dir) if (f.name == name) return &f;
        return nullptr;
    }
};

// ---------------------------------------------------------------------------
// Decodifica immagini
// ---------------------------------------------------------------------------
enum Kind { K_BITMAP, K_SPRITE, K_MASK };
static const char *kindName(Kind k) { return k == K_BITMAP ? "bitmap" : k == K_SPRITE ? "sprite" : "maschera"; }

struct Entry {
    int id; int ptr; int w, h, flags; int gap; Kind kind;
};

// Bitmap multicolor: ogni byte = 4 pixel larghi 2 -> 8 pixel schermo per cella
static Image decodeBitmap(const byte *m, int w, int h) {
    const byte *pix = m + 3;
    int cellRows = ((h - 1) >> 3) + 1;
    const byte *scr = pix + w * h;
    const byte *ram = scr + w * cellRows;
    Image img(w * 8, h);
    for (int y = 0; y < h; ++y)
        for (int cx = 0; cx < w; ++cx) {
            byte d = pix[y * w + cx];
            int ci = (y >> 3) * w + cx;
            for (int p = 0; p < 4; ++p) {
                int bits = (d >> (6 - p * 2)) & 3;
                if (bits == 0) continue;            // colore di sfondo -> trasparente
                int col = bits == 1 ? (scr[ci] >> 4) : bits == 2 ? (scr[ci] & 15) : (ram[ci] & 15);
                img.set(cx * 8 + p * 2, y, col);
                img.set(cx * 8 + p * 2 + 1, y, col);
            }
        }
    return img;
}

static Image decodeSprite(const byte *m, int w, int h, int flags) {
    const byte *pix = m + 3;
    bool mc = flags & 0x10;
    int color = flags & 15;
    Image img(w * 8, h);
    for (int y = 0; y < h; ++y)
        for (int bx = 0; bx < w; ++bx) {
            byte d = pix[y * w + bx];
            if (mc) {
                for (int p = 0; p < 4; ++p) {
                    int bits = (d >> (6 - p * 2)) & 3;
                    if (!bits) continue;
                    int col = bits == 1 ? SPRITE_MC0 : bits == 2 ? color : SPRITE_MC1;
                    img.set(bx * 8 + p * 2, y, col);
                    img.set(bx * 8 + p * 2 + 1, y, col);
                }
            } else {
                for (int p = 0; p < 8; ++p)
                    if (d & (0x80 >> p)) img.set(bx * 8 + p, y, color);
            }
        }
    return img;
}

// Versione "grezza" in scala di grigi: utile per ricolorare (00 trasparente, 01/10/11 = 3 grigi)
static Image decodeRaw(const byte *m, int w, int h, bool hires) {
    const byte *pix = m + 3;
    static const byte G[4] = {0, 85, 170, 255};
    Image img(w * 8, h);
    for (int y = 0; y < h; ++y)
        for (int bx = 0; bx < w; ++bx) {
            byte d = pix[y * w + bx];
            if (hires) {
                for (int p = 0; p < 8; ++p)
                    if (d & (0x80 >> p)) img.setRGB(bx * 8 + p, y, 255, 255, 255);
            } else {
                for (int p = 0; p < 4; ++p) {
                    int bits = (d >> (6 - p * 2)) & 3;
                    if (!bits) continue;
                    img.setRGB(bx * 8 + p * 2, y, G[bits], G[bits], G[bits]);
                    img.setRGB(bx * 8 + p * 2 + 1, y, G[bits], G[bits], G[bits]);
                }
            }
        }
    return img;
}

// Bitmap a schermo intero (formato Koala-like usato da "PIC A TITLE")
static Image decodeFullBitmap(const byte *bmp, const byte *scr, const byte *ram, int bg) {
    Image img(320, 200);
    for (int cy = 0; cy < 25; ++cy)
        for (int cx = 0; cx < 40; ++cx) {
            int ci = cy * 40 + cx;
            for (int r = 0; r < 8; ++r) {
                byte d = bmp[ci * 8 + r];
                for (int p = 0; p < 4; ++p) {
                    int bits = (d >> (6 - p * 2)) & 3;
                    int col = bits == 0 ? bg : bits == 1 ? (scr[ci] >> 4) : bits == 2 ? (scr[ci] & 15) : (ram[ci] & 15);
                    img.set(cx * 8 + p * 2, cy * 8 + r, col);
                    img.set(cx * 8 + p * 2 + 1, cy * 8 + r, col);
                }
            }
        }
    return img;
}

static Image decodeCharset(const std::vector<byte> &rom) {
    // 2 set da 256 caratteri (maiuscolo/grafico e minuscolo), 32 per riga
    int sets = (int)rom.size() / 2048;
    Image img(32 * 8, sets * 8 * 8);
    for (int ch = 0; ch < sets * 256; ++ch) {
        int ox = (ch % 32) * 8, oy = (ch / 32) * 8;
        for (int r = 0; r < 8; ++r) {
            byte d = rom[ch * 8 + r];
            for (int b = 0; b < 8; ++b)
                if (d & (0x80 >> b)) img.setRGB(ox + b, oy + r, 255, 255, 255);
        }
    }
    return img;
}

// Replica di cCreep::roomSetColours (creep.cpp): il gioco scrive il colore della stanza
// dentro i dati colore di muri, pavimenti e porte prima di disegnarli.
static const int ROOM_COLOR_ADDRS[] = {
    0x6481,0x648E,0x649B,0x65CC,0x65CE,0x6EAE,0x6EAF,0x6EB0,0x6EC6,0x6EC7,0x6EC8,0x6EDB,0x6EDC,0x6EDD,
    0x6EED,0x6EEE,0x6EEF,0x6EFC,0x6EFD,0x6EFE,0x6F08,0x6F09,0x6F0A};
static void roomSetColours(std::vector<byte> &mem, int color) {
    byte c = (byte)(((color & 15) << 4) | (color & 15));
    for (int a : ROOM_COLOR_ADDRS) mem[a] = c;
    for (int y = 0; y < 8; ++y) mem[0x6FB2 + y] = mem[0x6FF5 + y] = mem[0x7038 + y] = mem[0x707B + y] = c;
    mem[0x6584] = (byte)((c & 0x0F) | 0x10);
    mem[0x659B] = mem[0x65CD] = (byte)((c & 0xF0) | 0x01);
}
static bool usesRoomColor(int from, int to) {   // [from, to)
    auto in = [&](int a) { return a >= from && a < to; };
    for (int a : ROOM_COLOR_ADDRS) if (in(a)) return true;
    for (int y = 0; y < 8; ++y) if (in(0x6FB2 + y) || in(0x6FF5 + y) || in(0x7038 + y) || in(0x707B + y)) return true;
    return in(0x6584) || in(0x659B) || in(0x65CD);
}

static std::string hex(int v, int digits) {
    char buf[16]; snprintf(buf, sizeof buf, "%0*X", digits, v); return buf;
}

static void writePalette(const fs::path &dir) {
    fs::create_directories(dir);
    std::ofstream gpl(dir / "c64.gpl");
    gpl << "GIMP Palette\nName: Commodore 64 (Dr. Creep)\nColumns: 8\n#\n";
    std::ofstream js(dir / "c64.json");
    js << "[\n";
    std::ofstream hx(dir / "c64.hex");
    Image sw(16 * 32, 32);
    for (int i = 0; i < 16; ++i) {
        gpl << (int)C64PAL[i][0] << " " << (int)C64PAL[i][1] << " " << (int)C64PAL[i][2] << "\t" << i << " " << C64NAMES[i] << "\n";
        std::string h = hex(C64PAL[i][0], 2) + hex(C64PAL[i][1], 2) + hex(C64PAL[i][2], 2);
        js << "  {\"indice\": " << i << ", \"nome\": \"" << C64NAMES[i] << "\", \"hex\": \"#" << h << "\"}" << (i < 15 ? "," : "") << "\n";
        hx << h << "\n";
        for (int y = 0; y < 32; ++y) for (int x = 0; x < 32; ++x) sw.set(i * 32 + x, y, i);
    }
    js << "]\n";
    sw.save(dir / "c64_palette.png");
}

static fs::path findD64() {
    for (const char *d : {".", "data", "../data"}) {
        std::error_code ec;
        if (!fs::is_directory(d, ec)) continue;
        for (auto &e : fs::directory_iterator(d, ec)) {
            std::string ext = e.path().extension().string();
            std::transform(ext.begin(), ext.end(), ext.begin(), ::tolower);
            if (ext == ".d64") return e.path();
        }
    }
    return {};
}

static std::vector<byte> readFile(const fs::path &p) {
    std::ifstream f(p, std::ios::binary);
    if (!f) return {};
    return std::vector<byte>(std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>());
}

static int run(int argc, char **argv) {
    fs::path d64path = argc > 1 ? fs::path(argv[1]) : findD64();
    if (d64path.empty()) {
        std::cout << "Nessun file .D64 trovato.\nUso: CreepAssets.exe <file.d64> [cartella_uscita]\n"
                     "(oppure metti il .D64 nella stessa cartella di CreepAssets.exe)\n";
        return 1;
    }
    fs::path out = argc > 2 ? fs::path(argv[2]) : fs::path("asset_estratti");
    int roomColor = argc > 3 ? atoi(argv[3]) & 15 : 0x0D;   // colore stanza predefinito: verde chiaro

    D64 disk;
    if (!disk.load(d64path)) { std::cout << "Impossibile leggere " << d64path.string() << " (non e' un D64 valido?)\n"; return 1; }
    std::cout << "Disco: " << d64path.string() << "\nUscita: " << fs::absolute(out).string() << "\n\n";
    fs::create_directories(out);

    auto dir = disk.directory();
    {
        std::ofstream csv(out / "file_disco.csv");
        csv << "nome;tipo;blocchi;traccia;settore\n";
        for (auto &f : dir) csv << f.name << ";" << hex(f.type, 2) << ";" << f.blocks << ";" << f.track << ";" << f.sector << "\n";
    }

    writePalette(out / "palette");

    // Set di caratteri C64 (dal motore: data/char.rom)
    for (fs::path p : {d64path.parent_path() / "char.rom", fs::path("data/char.rom"), fs::path("char.rom")}) {
        auto rom = readFile(p);
        if (rom.size() >= 2048) {
            Image cs = decodeCharset(rom);
            cs.save(out / "font" / "c64_charset.png");
            cs.scaled(4).save(out / "font" / "c64_charset_4x.png");
            std::cout << "Font C64 esportato da " << p.string() << "\n";
            break;
        }
    }

    // Schermata del titolo
    if (const D64File *t = disk.find("PIC A TITLE", dir)) {
        auto b = disk.read(*t);
        if (b.size() >= 2 + 0x2328 + 1000) {
            const byte *p = b.data() + 2;
            Image img = decodeFullBitmap(p, p + 0x1F40, p + 0x2328, 1);
            img.save(out / "titolo" / "titolo.png");
            img.scaled(4).save(out / "titolo" / "titolo_4x.png");
            std::cout << "Schermata del titolo esportata\n";
        }
    }

    // OBJECT: tabella grafica
    const D64File *objf = disk.find("OBJECT", dir);
    if (!objf) { std::cout << "File OBJECT non trovato sul disco: e' il D64 di Dr. Creep?\n"; return 1; }
    auto obj = disk.read(*objf);
    if (obj.size() < 3) { std::cout << "File OBJECT vuoto\n"; return 1; }
    int loadAddr = obj[0] | (obj[1] << 8);
    std::vector<byte> mem(0x10000, 0);
    size_t n = std::min(obj.size() - 2, (size_t)(0x10000 - loadAddr));
    memcpy(&mem[loadAddr], obj.data() + 2, n);
    int memEnd = loadAddr + (int)n;
    std::vector<byte> memOriginal = mem;
    roomSetColours(mem, roomColor);
    std::cout << "OBJECT: " << n << " byte caricati a $" << hex(loadAddr, 4) << "\n";

    // Lettura della tabella: si ferma quando la tabella raggiungerebbe i dati puntati
    std::vector<Entry> entries;
    int bound = memEnd;
    for (int id = 0; id < 512; ++id) {
        int a = TABLE_ADDR + id * 2;
        if (a + 1 >= bound || a + 1 >= memEnd) break;
        int ptr = mem[a] | (mem[a + 1] << 8);
        if (ptr < loadAddr || ptr + 3 > memEnd) continue;
        if (ptr > TABLE_ADDR && ptr < bound) bound = ptr;
        Entry e{id, ptr, mem[ptr], mem[ptr + 1], mem[ptr + 2], 0, K_MASK};
        entries.push_back(e);
    }
    // Ultime voci lette oltre il limite (puntano dentro la tabella stessa): scartate
    entries.erase(std::remove_if(entries.begin(), entries.end(), [&](const Entry &e) {
        return TABLE_ADDR + e.id * 2 + 1 >= bound; }), entries.end());

    // Dimensione disponibile = distanza dal puntatore successivo
    std::set<int> starts;
    for (auto &e : entries) starts.insert(e.ptr);
    starts.insert(TABLE_ADDR);
    starts.insert(memEnd);
    for (auto &e : entries) {
        auto it = starts.upper_bound(e.ptr);
        e.gap = (it == starts.end() ? memEnd : *it) - e.ptr;
    }

    std::ofstream csv(out / "indice.csv");
    csv << "id;id_hex;tipo;larghezza_byte;altezza;larghezza_px;flag_hex;colore;multicolor;doppia_larghezza;doppia_altezza;colore_stanza;indirizzo;file\n";
    std::ostringstream html;
    html << "<!DOCTYPE html><html lang=\"it\"><head><meta charset=\"utf-8\"><title>Dr. Creep - asset grafici</title>"
            "<style>body{background:#1b1b1f;color:#ddd;font:13px system-ui,sans-serif;margin:24px}"
            "h1{font-size:20px}.g{display:flex;flex-wrap:wrap;gap:12px}.c{background:#2a2a30;padding:8px;border-radius:6px;text-align:center}"
            ".c img{image-rendering:pixelated;background:repeating-conic-gradient(#333 0 25%,#3c3c44 0 50%) 0 0/16px 16px;display:block;margin:0 auto 6px}"
            ".t{color:#9ad284}.s{color:#70a4b2}.m{color:#9a6759}</style></head><body>"
            "<h1>The Castles of Dr. Creep &ndash; asset grafici estratti</h1>"
            "<p>Immagini a 4x. Verde = bitmap (oggetti/tile con colori), azzurro = sprite, rosso = maschere/testi senza colore. "
            "&#9679; = prende il colore della stanza (varianti in colori_stanza/).</p><div class=\"g\">";

    int counts[3] = {0, 0, 0};
    for (auto &e : entries) {
        if (e.w == 0 || e.h == 0 || e.w > 40 || e.h > 200) continue;
        int need = 3 + e.w * e.h;
        int cellRows = ((e.h - 1) >> 3) + 1;
        int needColor = need + 2 * e.w * cellRows;
        if (e.ptr + need > memEnd) continue;
        // Gli sprite hanno sempre un colore nel byte di flag e al massimo 3 byte x 21 righe (hardware VIC-II).
        // Le immagini bitmap hanno flag 0; i loro dati colore possono sovrapporsi all'immagine successiva
        // (risparmio di memoria dell'originale), quindi non si puo' usare lo spazio libero per classificarle.
        if (e.flags != 0 && e.w <= 3 && e.h <= 21) e.kind = K_SPRITE;
        else if (e.ptr + needColor <= memEnd) e.kind = K_BITMAP;
        else e.kind = K_MASK;
        bool roomDep = e.kind == K_BITMAP && usesRoomColor(e.ptr + need, e.ptr + needColor);
        const byte *m = &mem[e.ptr];
        bool hiresSprite = e.kind == K_SPRITE && !(e.flags & 0x10);
        Image img = e.kind == K_BITMAP ? decodeBitmap(m, e.w, e.h)
                  : e.kind == K_SPRITE ? decodeSprite(m, e.w, e.h, e.flags)
                                       : decodeRaw(m, e.w, e.h, false);
        std::string base = "id_" + std::string(e.id < 100 ? (e.id < 10 ? "00" : "0") : "") + std::to_string(e.id) + "_" + hex(e.id, 2) + "_" + kindName(e.kind);
        std::string folder = e.kind == K_BITMAP ? "bitmap" : e.kind == K_SPRITE ? "sprite" : "maschere";
        img.save(out / "immagini_1x" / folder / (base + ".png"));
        img.scaled(4).save(out / "immagini_4x" / folder / (base + ".png"));
        decodeRaw(m, e.w, e.h, hiresSprite).save(out / "grezzo_scala_grigi" / folder / (base + ".png"));
        if (roomDep) {
            // Varianti nei 16 colori stanza possibili
            for (int c = 0; c < 16; ++c) {
                std::vector<byte> tmp = memOriginal;
                roomSetColours(tmp, c);
                decodeBitmap(&tmp[e.ptr], e.w, e.h).scaled(4).save(
                    out / "colori_stanza" / (base) / (base + "_colore_" + std::string(c < 10 ? "0" : "") + std::to_string(c) + ".png"));
            }
        }
        counts[e.kind]++;

        csv << e.id << ";" << hex(e.id, 2) << ";" << kindName(e.kind) << ";" << e.w << ";" << e.h << ";" << e.w * 8 << ";"
            << hex(e.flags, 2) << ";" << (e.flags & 15) << ";" << ((e.flags & 0x10) ? 1 : 0) << ";"
            << ((e.flags & 0x80) ? 1 : 0) << ";" << ((e.flags & 0x40) ? 1 : 0) << ";" << (roomDep ? 1 : 0) << ";$" << hex(e.ptr, 4) << ";"
            << "immagini_1x/" << folder << "/" << base << ".png\n";
        const char *cls = e.kind == K_BITMAP ? "t" : e.kind == K_SPRITE ? "s" : "m";
        html << "<div class=\"c\"><img src=\"immagini_4x/" << folder << "/" << base << ".png\" width=\"" << img.w * 4
             << "\" height=\"" << img.h * 4 << "\"><span class=\"" << cls << "\">#" << e.id << " ($" << hex(e.id, 2) << ")</span><br>"
             << img.w << "&times;" << img.h << (roomDep ? " &#9679;" : "") << "</div>";
    }
    html << "</div></body></html>\n";
    std::ofstream(out / "indice.html") << html.str();

    std::cout << "\nEsportate " << counts[0] << " bitmap, " << counts[1] << " sprite, " << counts[2] << " maschere.\n"
              << "Apri " << (out / "indice.html").string() << " per l'anteprima.\n";
    return 0;
}

int main(int argc, char **argv) {
    int rc = run(argc, argv);
#ifdef _WIN32
    if (argc < 2) {   // avviato con doppio clic: lascia leggere il risultato
        std::cout << "\nPremi Invio per chiudere...";
        std::cin.get();
    }
#endif
    return rc;
}
