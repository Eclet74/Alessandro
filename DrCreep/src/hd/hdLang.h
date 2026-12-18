/*
 *  The Castles of Dr. Creep - HD texts in other languages
 *  -------------------------------------------------------
 *  (0.77.0) The game is in English; with the "Language" setting on Italian the HD texts
 *  (menus, panels, messages, credits) and the original C64 texts (title, map, rooms of the
 *  Tutorial, best times...) are shown translated. Castle names and the texts drawn in the
 *  pictures stay as they are.
 *
 *  Strings are returned in ISO-8859-1 (the renderer draws one byte per character, the
 *  byte being the Unicode code point), the tables in hdLang.cpp are written in UTF-8.
 */

#ifndef HD_LANG_H
#define HD_LANG_H

#include <string>
#include <vector>

namespace hdLang {
    enum { EN = 0, IT = 1, COUNT = 2 };

    bool        italian();
    const char *name(int pLang);                    // "English", "Italiano"

    // An HD text: its translation, or the text itself in English. The pointer stays valid.
    const char *T(const char *pEnglish);
    std::string T(const std::string &pEnglish);

    // A C64 text (upper case, as printed by the game). A paragraph: its lines, top to bottom;
    // pWidths the width of each line in characters. On success pOut holds one line for each
    // line of the paragraph, already in its final case (sentence case for the body texts).
    bool        c64Paragraph(const std::vector<std::string> &pLines, const std::vector<int> &pWidths,
                             std::vector<std::string> &pOut);
    bool        c64Line(const std::string &pLine, std::string &pOut);

    std::string upper(const std::string &pLatin1);  // upper case, accented letters included
}

#endif
