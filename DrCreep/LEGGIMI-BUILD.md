# The Castles of Dr. Creep – build Windows

Questa cartella contiene i sorgenti di **DrCreep-master** (reimplementazione open source in C++/SDL2
del gioco C64 del 1984, di Robert Crossfield, licenza GPL v3) adattati per una compilazione
Windows stand-alone.

## Cosa c'è nello zip originale

Il "codice decodificato" del gioco C64 è già il risultato del reverse engineering del codice macchina 6502:

| Cartella | Contenuto |
|---|---|
| `src/creep.cpp` | Logica di gioco tradotta dal 6502 (oggetti, stanze, porte, mummie, raggi, Frankenstein…) |
| `src/castleManager.cpp`, `src/d64.cpp` | Lettura dei castelli dal file disco C64 `.D64` |
| `src/vic-ii/` | Emulazione del chip grafico VIC-II (bitmap multicolor, sprite) |
| `src/resid-0.16/`, `src/sound/` | Emulazione del chip sonoro SID (reSID) |
| `src/builder.cpp` | Editor di castelli (aggiunta non presente nell'originale) |
| `src/graphics/` | Finestra e rendering con SDL2 |

## Modifiche fatte

- Nuovo `Makefile.mingw` + `build-windows.sh`: cross-compilazione con MinGW-w64, SDL2 linkata
  staticamente → un unico `DrCreep.exe` senza DLL da distribuire.
- Opzioni `-std=gnu++14` e `UNICODE` (come il progetto Visual Studio originale).
- Icona dell'applicazione (`win/`).
- `src/castleManager.cpp`, `src/debug.cpp`: su Windows gli errori (es. file `.D64` mancante)
  vengono mostrati con una finestra di messaggio. Prima venivano scritti su una console che
  nella versione a finestra non esiste: il programma restava appeso in modo invisibile.

## Compilare

Da Linux (Ubuntu/Debian):

```bash
sudo apt-get install g++-mingw-w64-x86-64-posix make curl zip
./build-windows.sh
```

Risultato: `dist/DrCreep-Windows.zip`.

In alternativa su Windows si può usare il progetto Visual Studio 2019 presente nello zip originale
(`project/vs2019/creep.sln`, richiede SDL2 da NuGet).

## Giocare

Vedi `LEGGIMI.txt`: serve l'immagine disco originale `.D64` del gioco nella cartella `data`
(non inclusa: i castelli, la grafica e i suoni vengono letti da lì).
