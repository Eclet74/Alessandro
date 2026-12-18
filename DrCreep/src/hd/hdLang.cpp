/*
 *  The Castles of Dr. Creep - HD texts in other languages (see hdLang.h)
 */

#include "hdLang.h"
#include "hdSettings.h"
#include "hdLangTables.h"

#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <cctype>
#include <map>
#include <set>

namespace {

// UTF-8 (the tables) to ISO-8859-1 (the renderer); characters past U+00FF become '?'
std::string latin1(const char *pUtf8) {
    std::string out;
    for (const unsigned char *p = (const unsigned char *)pUtf8; *p;) {
        unsigned cp = *p;
        int extra = cp < 0x80 ? 0 : (cp >> 5) == 6 ? 1 : (cp >> 4) == 14 ? 2 : (cp >> 3) == 30 ? 3 : 0;
        if (extra) cp &= (0x3F >> extra);
        ++p;
        for (int i = 0; i < extra && (*p & 0xC0) == 0x80; ++i, ++p) cp = (cp << 6) | (*p & 0x3F);
        if (cp == 0x2019) cp = '\'';                   // typographic apostrophe
        out += cp < 0x100 ? (char)cp : '?';
    }
    return out;
}

// runs of spaces count as one in the keys of the C64 texts
std::string squeeze(const std::string &pText) {
    std::string out;
    for (char c : pText)
        if (!(c == ' ' && !out.empty() && out.back() == ' ')) out += c;
    return out;
}

struct sTable {
    std::map<std::string, std::string> ui, c64;
    sTable() {
        for (const hdLangPair *p = kItUi; p->en; ++p) ui[p->en] = latin1(p->tr);
        for (const hdLangPair *p = kItC64; p->en; ++p) c64[squeeze(p->en)] = latin1(p->tr);
    }
};

const sTable &table() { static sTable t; return t; }

// Test aid: DRCREEP_TEXTS prints, once each, the texts with no translation
void missing(const char *pKind, const std::string &pText) {
    static const bool log = getenv("DRCREEP_TEXTS") != nullptr;
    static std::set<std::string> seen;
    if (!log || !seen.insert(pText).second) return;
    std::string t = pText;
    for (auto &c : t) if (c == '\n') c = '|';
    printf("TEXT %s [%s]\n", pKind, t.c_str());
    fflush(stdout);
}

// numbers in a C64 line become '#' in its key; they are put back in the translation
std::string numberKey(const std::string &pLine, std::vector<std::string> &pNumbers) {
    std::string key;
    for (size_t i = 0; i < pLine.size();) {
        if (isdigit((unsigned char)pLine[i])) {
            size_t e = i;
            while (e < pLine.size() && (isdigit((unsigned char)pLine[e]) || pLine[e] == ':' || pLine[e] == '.')
                   && !(pLine[e] == '.' && (e + 1 >= pLine.size() || !isdigit((unsigned char)pLine[e + 1]))))
                ++e;
            pNumbers.push_back(pLine.substr(i, e - i));
            key += '#';
            i = e;
        } else
            key += pLine[i++];
    }
    return squeeze(key);
}

std::string numbersBack(const std::string &pText, const std::vector<std::string> &pNumbers) {
    std::string out;
    size_t n = 0;
    for (char c : pText)
        if (c == '#' && n < pNumbers.size()) out += pNumbers[n++];
        else out += c;
    return out;
}

// a paragraph spread over pWidths.size() lines, each about as full as the original one
std::vector<std::string> reflow(const std::string &pText, const std::vector<int> &pWidths) {
    const size_t n = pWidths.size();
    std::vector<std::string> parts;
    {   // explicit line breaks in the table win
        size_t a = 0, b;
        while ((b = pText.find('\n', a)) != std::string::npos) { parts.push_back(pText.substr(a, b - a)); a = b + 1; }
        parts.push_back(pText.substr(a));
        if (parts.size() == n) return parts;
    }
    std::vector<std::string> words;
    {
        std::string w;
        for (char c : pText) {
            if (c == ' ' || c == '\n') { if (!w.empty()) words.push_back(w); w.clear(); }
            else w += c;
        }
        if (!w.empty()) words.push_back(w);
    }
    // the narrowest line length (in characters, relative to each original line) that still
    // takes the whole text in n lines: lines evenly full
    auto wrap = [&](double pScale, std::vector<std::string> *pOut) {
        size_t l = 0, len = 0;
        if (pOut) pOut->assign(n, "");
        for (const auto &w : words) {
            const double cap = pScale * std::max(1, pWidths[std::min(l, n - 1)]);
            const size_t add = (len ? len + 1 : 0) + w.size();
            if (len && add > cap) { ++l; len = 0; }
            if (l >= n) return false;
            if (pOut) { if (len) (*pOut)[l] += ' '; (*pOut)[l] += w; }
            len = len ? len + 1 + w.size() : w.size();
        }
        return true;
    };
    double lo = 0.3, hi = 4.0;
    while (!wrap(hi, nullptr)) hi *= 2;
    for (int it = 0; it < 30; ++it) {
        const double mid = (lo + hi) / 2;
        if (wrap(mid, nullptr)) hi = mid; else lo = mid;
    }
    std::vector<std::string> out;
    wrap(hi, &out);
    return out;
}

}

namespace hdLang {

bool italian() { return sHDSettings::get().lang == IT; }

const char *name(int pLang) { return pLang == IT ? "Italiano" : "English"; }

const char *T(const char *pEnglish) {
    if (!italian() || !pEnglish || !*pEnglish) return pEnglish;
    const auto &ui = table().ui;
    auto it = ui.find(pEnglish);
    if (it == ui.end()) {
        for (const char *c = pEnglish; *c; ++c)
            if (isalpha((unsigned char)*c)) { missing("ui", pEnglish); break; }
        return pEnglish;
    }
    return it->second.c_str();
}

std::string T(const std::string &pEnglish) { return T(pEnglish.c_str()); }

bool c64Line(const std::string &pLine, std::string &pOut) {
    if (!italian()) return false;
    std::vector<std::string> nums;
    const std::string key = numberKey(pLine, nums);
    const auto &c64 = table().c64;
    auto it = c64.find(key);
    if (it == c64.end()) {
        bool letters = false;
        for (char c : key) if (isalpha((unsigned char)c)) letters = true;
        if (letters) missing("c64", key);
        return false;
    }
    pOut = numbersBack(it->second, nums);
    return true;
}

bool c64Paragraph(const std::vector<std::string> &pLines, const std::vector<int> &pWidths,
                  std::vector<std::string> &pOut) {
    if (!italian() || pLines.size() < 2) return false;
    std::vector<std::string> nums;
    std::string key;
    for (size_t i = 0; i < pLines.size(); ++i) {
        if (i) key += '\n';
        key += numberKey(pLines[i], nums);
    }
    const auto &c64 = table().c64;
    auto it = c64.find(key);
    if (it == c64.end()) { missing("c64", key); return false; }
    pOut = reflow(numbersBack(it->second, nums), pWidths);
    return true;
}

std::string upper(const std::string &pLatin1) {
    std::string out = pLatin1;
    for (auto &c : out) {
        unsigned char u = (unsigned char)c;
        if (u >= 'a' && u <= 'z') c = (char)(u - 32);
        else if (u >= 0xE0 && u <= 0xFE && u != 0xF7) c = (char)(u - 32);
    }
    return out;
}

}
