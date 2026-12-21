/* Sostituto minimo di dplayx.dll per Millennium Remake (Blitz3D).
   Il runtime Blitz3D importa DirectPlay solo per il gioco in rete, che Millennium non usa.
   Messa accanto a millennium.exe evita che Windows 8/10/11 chieda di installare DirectPlay.
   Tutte le funzioni rispondono "non disponibile". */
#include <windows.h>
#define DPERR_UNAVAILABLE ((HRESULT)0x88770438L)
__declspec(dllexport) HRESULT WINAPI DirectPlayCreate(void *g, void **pp, void *u) { if (pp) *pp = 0; return DPERR_UNAVAILABLE; }
__declspec(dllexport) HRESULT WINAPI DirectPlayEnumerateA(void *cb, void *ctx) { return DPERR_UNAVAILABLE; }
__declspec(dllexport) HRESULT WINAPI DirectPlayEnumerateW(void *cb, void *ctx) { return DPERR_UNAVAILABLE; }
__declspec(dllexport) HRESULT WINAPI DirectPlayLobbyCreateA(void *g, void **pp, void *u, void *d, DWORD n) { if (pp) *pp = 0; return DPERR_UNAVAILABLE; }
__declspec(dllexport) HRESULT WINAPI DirectPlayLobbyCreateW(void *g, void **pp, void *u, void *d, DWORD n) { if (pp) *pp = 0; return DPERR_UNAVAILABLE; }
BOOL WINAPI DllMain(HINSTANCE h, DWORD r, LPVOID p) { return TRUE; }
