/*
 *  The Castles of Dr. Creep 
 *  ------------------------
 *
 *  Copyright (C) 2009-2016 Robert Crossfield
 *
 *  This program is free software; you can redistribute it and/or modify
 *  it under the terms of the GNU General Public License as published by
 *  the Free Software Foundation; either version 3 of the License, or
 *  (at your option) any later version.
 *
 *  This program is distributed in the hope that it will be useful,
 *  but WITHOUT ANY WARRANTY; without even the implied warranty of
 *  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *  GNU General Public License for more details.
 *
 *  You should have received a copy of the GNU General Public License along
 *  with this program; if not, write to the Free Software Foundation, Inc.,
 *  51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.
 *
 *  ------------------------------------------
 *  Game: the parts of the HD edition (0.72.0, moved out of creep.cpp): the HD options
 *  menu and settings, credits, room ambience, gameplay options and statistics
 */

#include "stdafx.h"
#include "vic-ii/screen.h"
#include "vic-ii/sprite.h"
#include "playerInput.h"
#include "castle/castle.h"
#include "castle/objects/object.hpp"
#include "castleManager.h"
#include "creep.h"
#include "version.h"
#include "sound/sound.h"
#include "debug.h"
#include "hd/hdRenderer.h"
#include "hd/hdSettings.h"
#include "hd/hdLang.h"
#include "hd/hdAudio.h"

// HD: the options menu is drawn by the renderer from the menu items and the game state
void cCreep::optionsMenuHD() {
	std::vector<cHDRenderer::sMenuEntry> items;
	for( int X = 0; X <= mMemory[ 0x239A ]; X += 4 ) {
		cHDRenderer::sMenuEntry e;
		e.action = (int8_t) mMemory[ 0xBA02 + X ];
		if( e.action == eMenuAction_ChangeLevel && mOptionsNoCastles )
			break;							// (0.75.0) F2: the castles are on F1, at the crossroads
		if( e.action == eMenuAction_ChangeLevel ) {
			cCastleInfo *castle = mCastleManager->castleInfoGet( (X - 0x10) / 4 );
			e.text = castle ? castle->nameGet() : "";
		}
		items.push_back( e );
	}
	int loaded = mMemory[ 0x2399 ] == 0xFF ? -1 : mMemory[ 0x2399 ] / 4;
	cHDRenderer::get().menuSet( true, items, mOptionsMenuCurrentItem / 4, loaded, mUnlimitedLives != 0, mOptionsSetting );
}

// HD: show or hide the C64 '>' beside a menu item (the text screen under the HD menu)
void cCreep::optionsPointer( byte pItem, bool pOn ) {
	byte Y = mMemory[ 0xBA01 + pItem ];
	word w = mMemory[ 0x5CE6 + Y ];
	w += (mMemory[ 0x5D06 + Y ] + 4) << 8;
	mMemory[ w + mMemory[ 0xBA00 + pItem ] - 2 ] = pOn ? 0x3E : 0x20;
}

// HD (0.72.0): the settings rows sit between the last game option (0x0C, close menu) and the
// first castle (0x10); they are not C64 menu items (0x10 is the first castle everywhere), so
// they are moved through here. Returns true when the input was used.
bool cCreep::optionsSettingsNav() {
	sHDSettings &cfg = sHDSettings::get();
	const bool hasCastles = mMemory[ 0x239A ] >= 0x10 && !mOptionsNoCastles;	// (0.75.0) F2: no castles
	if( mOptionsSetting < 0 ) {
		if( mJoyButtonState || ( mJoystickInput != 0 && mJoystickInput != 4 ) )
			return false;
		const byte cur = mOptionsMenuCurrentItem;
		if( mJoystickInput == 4 && cur == 0x0C )
			mOptionsSetting = 0;
		else if( mJoystickInput == 0 && cur == 0x10 ) {
			mOptionsSetting = 4;
			mOptionsMenuCurrentItem = 0x0C;
		} else
			return false;
		optionsPointer( cur, false );
		return true;
	}
	if( mJoyButtonState ) {
		switch( mOptionsSetting ) {
		case 0: if( cfg.gpuAvailable ) cfg.gpu = !cfg.gpu; break;		// no card: inert
		case 1: cfg.safeEntry = !cfg.safeEntry; break;
		case 2: cfg.easy = !cfg.easy; break;
		case 3: cfg.mapHints = !cfg.mapHints; break;
		case 4: cfg.lang = cfg.lang == hdLang::IT ? hdLang::EN : hdLang::IT; break;	// (0.77.0)
		}
		cfg.save();
		optionsMenuHD();
		mScreen->drawStandardText( &mMemory[ 0x400 ], 0x1000, &mMemory[ 0xD800 ]);
		while( mJoyButtonState ) {				// one toggle per press
			interruptWait( 1 );
			hw_Update();
			KeyboardJoystickMonitor( 0 );
		}
		return true;
	}
	if( mJoystickInput == 2 ) {				// Right: to the castles
		if( !hasCastles ) return true;
		mOptionsLeftSetting = mOptionsSetting;
		mOptionsSetting = -1;
		mOptionsMenuCurrentItem = (mMemory[ 0x2399 ] != 0xFF && mMemory[ 0x2399 ] >= 0x10) ? mMemory[ 0x2399 ] : 0x10;
		optionsPointer( mOptionsMenuCurrentItem, true );
		return true;
	}
	if( mJoystickInput == 4 ) {
		if( mOptionsSetting < 4 ) ++mOptionsSetting;
		else {
			mOptionsSetting = -1;
			mOptionsMenuCurrentItem = hasCastles ? 0x10 : 0;
			optionsPointer( mOptionsMenuCurrentItem, true );
		}
		return true;
	}
	if( mJoystickInput == 0 ) {
		if( mOptionsSetting > 0 ) --mOptionsSetting;
		else {
			mOptionsSetting = -1;
			mOptionsMenuCurrentItem = 0x0C;
			optionsPointer( 0x0C, true );
		}
		return true;
	}
	return false;								// idle, or Left (nothing on the left of it)
}

int cCreep::tutorialCastle() {
	for( int i = 0; i < 0x18; ++i ) {
		cCastleInfo *castle = mCastleManager->castleInfoGet( i );
		if( !castle )
			break;
		std::string n = castle->nameGet();
		for( auto &c : n ) c = (char) tolower( (unsigned char) c );
		if( n == "tutorial" )
			return i;
	}
	return -1;
}

// HD: credits roll; action, Esc or F5 go back
void cCreep::creditsShow() {
	cHDRenderer &hd = cHDRenderer::get();
	hd.introHintsSet( false );
	hd.creditsStart();
	// (0.67.4, user) the credits have the opening music of the castle picture, in place of
	// the title music (back afterwards); it starts again if the credits outlast it
	cHDAudio &audio = cHDAudio::get();
	const cHDAudio::eMusic creditsMusic = audio.musicGet();
	// (played directly: hdEffect is silent on the title screen; not with F6 music off)
	const bool creditsTune = mDisableSoundEffects != 1 && audio.mute() == 0 &&
		audio.effectAvailable( SOUND_HD_INTRO ) && audio.effectPlay( SOUND_HD_INTRO );
	if( creditsTune )
		audio.musicSet( cHDAudio::eMusic_None );

	// wait for F5 to be released
	while( mInput->f5Get() && !mQuit ) {
		interruptWait( 1 );
		hw_Update();
	}
	for( ;; ) {
		interruptWait( 1 );
		hw_Update();
		KeyboardJoystickMonitor( 0 );
		if( mJoyButtonState || mRestorePressed || mInput->f5Get() || hd.creditsDone() || mQuit )
			break;
		if( creditsTune && audio.mute() == 0 && !audio.effectPlaying( SOUND_HD_INTRO ) )
			audio.effectPlay( SOUND_HD_INTRO );
	}
	// wait until the key or button is released, so it does not act on the screen below
	do {
		interruptWait( 1 );
		hw_Update();
		KeyboardJoystickMonitor( 0 );
	} while( (mJoyButtonState || mInput->f5Get()) && !mQuit );

	mRestorePressed = false;
	mJoyButtonState = 0;
	hd.creditsStop();
	if( creditsTune ) {
		audio.effectStop( SOUND_HD_INTRO );
		audio.musicSet( creditsMusic );
	}
	mScreen->bitmapRedrawSet();
}

// HD (0.63.0): background sounds by the theme of the room's backdrop: gears turning in the
// clockwork rooms, water dripping in the dungeons, a ghostly moan now and then in the gothic
// rooms (the ones with the mirrors), fans in the industrial rooms (0.64.0). Each is a pool of short pieces: a random one plays at a
// random moment, never the same one twice running
void cCreep::hdRoomAmbient() {
	if( mIntro || mDisableSoundEffects == 1 || !cHDRenderer::get().enabled() ) {
		mHdTheme.clear();
		return;
	}
	const std::string theme = cHDRenderer::get().roomTheme();
	const uint32_t now = SDL_GetTicks();
	int pool = -1; uint32_t gapMin = 0, gapMax = 0, first = 0;
	if( theme == "ingranaggi" )    { pool = SOUND_HD_ROOM_GEARS; gapMin = 0;     gapMax = 2500;  first = 300; }
	else if( theme == "prigione" ) { pool = SOUND_HD_ROOM_DRIPS; gapMin = 1500;  gapMax = 6000;  first = 800; }
	else if( theme == "gotica" )   { pool = SOUND_HD_ROOM_MOAN;  gapMin = 18000; gapMax = 40000; first = 5000; }
	else if( theme == "alchimia" ) { pool = SOUND_HD_ROOM_BUBBLE; gapMin = 4000; gapMax = 12000; first = 1500; }
	// (0.69.0, user) discreet and sporadic: the flooded crypt shares the dungeon drips and the
	// asylum laboratory the bubbling of the flasks (its tanks), both sparser
	// (0.76.0, user) the sloshing water pieces moved from the dungeons to the flooded crypts, sparser
	else if( theme == "cripta" )      { pool = SOUND_HD_ROOM_WATER;  gapMin = 9000;  gapMax = 22000; first = 2500; }
	else if( theme == "clinica" )     { pool = SOUND_HD_ROOM_BUBBLE; gapMin = 9000;  gapMax = 20000; first = 3000; }
	else if( theme == "laboratorio" ) { pool = SOUND_HD_ROOM_SPARKS; gapMin = 7000;  gapMax = 18000; first = 2500; }
	else if( theme == "caldaia" )     { pool = SOUND_HD_ROOM_STEAM;  gapMin = 8000;  gapMax = 20000; first = 3000; }
	// (0.76.0, user) the last two themes: a far off anvil in the forges (over the fire, below),
	// a gust of wind now and then in the mausoleums
	else if( theme == "forgia" )      { pool = SOUND_HD_ROOM_ANVIL;  gapMin = 12000; gapMax = 30000; first = 4000; }
	else if( theme == "mausoleo" )    { pool = SOUND_HD_ROOM_WIND;   gapMin = 9000;  gapMax = 22000; first = 2500; }

	if( theme != mHdTheme ) {
		static const bool log = getenv( "DRCREEP_LOG" ) != nullptr;	// test aid
		if( log ) { printf( "THEME %s\n", theme.c_str() ); fflush( stdout ); }
		mHdTheme = theme;
		mHdMoanNext = now + first + (pool == SOUND_HD_ROOM_MOAN ? (uint32_t)(rand() % 8000) : 0);
	}
	if( theme == "industriale" )		// (0.64.0) a steady hum, looped while in the room
		cHDAudio::get().ambientKeep( SOUND_HD_ROOM_FANS, 0.28f );	// (0.69.0, user) was 0.45
	if( theme == "biblioteca" )		// (0.71.0, user) the big clock ticking, low, for as long as one stays
		cHDAudio::get().ambientKeep( SOUND_HD_ROOM_CLOCK, 0.45f );
	if( theme == "forgia" )			// (0.76.0, user) the furnace fire, low
		cHDAudio::get().ambientKeep( SOUND_HD_ROOM_FIRE, 0.22f );	// (0.76.1, user: discreet) was 0.30
	if( pool < 0 || now < mHdMoanNext )
		return;
	// (0.76.0, user) in the dungeons, one time in four the chains rattle instead of a drip
	if( theme == "prigione" && rand() % 4 == 0 && cHDAudio::get().effectAvailable( SOUND_HD_ROOM_CHAINS ) )
		pool = SOUND_HD_ROOM_CHAINS;

	cHDAudio &audio = cHDAudio::get();
	int avail[SOUND_HD_ROOM_POOL], n = 0;
	for( int i = 0; i < SOUND_HD_ROOM_POOL; ++i )
		if( pool + i != mHdLastPiece && audio.effectAvailable( pool + i ) )
			avail[n++] = pool + i;
	if( !n ) { mHdMoanNext = now + 60000; return; }
	const int id = avail[rand() % n];
	hdEffect( id );
	mHdLastPiece = id;
	// gears and drips: the next piece starts as this one fades out, after a short random pause
	const uint32_t len = pool == SOUND_HD_ROOM_MOAN ? 0 : audio.effectMs( id );
	const uint32_t lap = len > 700 ? 700 : 0;
	mHdMoanNext = now + len - lap + gapMin + (uint32_t)(rand() % (gapMax - gapMin + 1));
}

// HD (0.72.0) end of castle statistics: the time spent in each room (game time, from one
// room's entry to the next), the slowest kept
void cCreep::statsRoomEnter( byte pPlayer, int pRoom ) {
	if( pPlayer > 1 ) return;
	const size_t now = mPlayersTime[ pPlayer ].mSeconds;
	if( mStats.room[ pPlayer ] >= 0 ) {
		const size_t d = now - mStats.roomT0[ pPlayer ];
		if( (int) d > mStats.slowSecs ) { mStats.slowSecs = (int) d; mStats.slowRoom = mStats.room[ pPlayer ]; }
	}
	mStats.room[ pPlayer ] = pRoom;
	mStats.roomT0[ pPlayer ] = now;
}

// HD (0.72.0) safe room entry: SAFE_MS of safety from the moment the player stands in the room
static const uint32_t SAFE_MS = 1500;

void cCreep::playerSafeUpdate() {
	for( int X = 0; X < 2; ++X ) {
		if( !mSafePending[X] || mMemory[ 0x780D + X ] != 0 ) continue;
		mSafePending[X] = false;
		if( !sHDSettings::get().safeEntry ) continue;
		mSafeUntil[X] = SDL_GetTicks() + SAFE_MS;
		cHDRenderer::get().safeSet( mMemory[ 0x34D1 + X ], mSafeUntil[X] );
	}
}

bool cCreep::playerSafe( byte pPlayer ) const {
	return pPlayer < 2 && mSafeUntil[pPlayer] && SDL_GetTicks() < mSafeUntil[pPlayer];
}

// 1203: 
// HD (0.72.0) end of castle statistics, shown on the escape screen
void cCreep::escapeStatsHD( byte pPlayer ) {
	if( pPlayer > 1 ) pPlayer = 0;
	statsRoomEnter( pPlayer, -1 );					// the last room's time
	mStats.room[ pPlayer ] = -1;
	int seen = 0, total = 0;
	for( word p = 0x7900; !(mMemory[ p ] & MAP_ROOM_STOP_DRAW) && total < 0x40; p += 8, ++total )
		if( mMemory[ p ] & MAP_ROOM_VISIBLE ) ++seen;
	auto hms = []( int t ) {
		char b[ 32 ];
		if( t >= 3600 ) snprintf( b, sizeof b, "%d:%02d:%02d", t / 3600, t / 60 % 60, t % 60 );
		else snprintf( b, sizeof b, "%d:%02d", t / 60, t % 60 );
		return std::string( b );
	};
	std::vector<std::pair<std::string, std::string>> rows;
	const int secs = (int) mPlayersTime[ pPlayer ].mSeconds;
	rows.push_back( { "Rooms explored", std::to_string( seen ) + hdLang::T( " of " ) + std::to_string( total ) } );
	if( seen > 0 ) rows.push_back( { "Average per room", hms( secs / seen ) } );
	if( mStats.slowSecs > 0 ) rows.push_back( { "Longest room", hms( mStats.slowSecs ) } );
	rows.push_back( { "Lives lost", std::to_string( mStats.deaths[ pPlayer ] ) } );
	if( sHDSettings::get().easy ) rows.push_back( { "Mode", "easy" } );
	cHDRenderer::get().escapeStatsSet( rows );
}

// HD (0.72.0) map key hints: the rooms on the map where keys were seen and are still there
void cCreep::mapHintsHD() {
	std::vector<cHDRenderer::sMapHint> hints;
	if( sHDSettings::get().mapHints )
		for( int r = 0; r < 0x40; ++r ) {
			if( mKeysSeen[r] <= 0 ) continue;
			const word p = 0x7900 + r * 8;
			if( !(mMemory[ p ] & MAP_ROOM_VISIBLE) ) continue;
			const int rx = mMemory[ p + 1 ], ry = mMemory[ p + 2 ];
			const int rows = mMemory[ p + 3 ] & 7, cols = (mMemory[ p + 3 ] >> 3) & 7;
			// (the same cells as the room squares: cHDRenderer::mapRoom)
			hints.push_back( { ((rx - 0x10) >> 2) * 8, ry >= 0xDC ? ry - 256 : ry, cols * 8, rows * 8 } );
		}
	cHDRenderer::get().mapHintsSet( hints );
}

// HD: play one of the effects the original does not have (SOUND_HD_*); false if the modern
// audio has no file for it
bool cCreep::hdEffect( int pId ) {
	if( mIntro || mDisableSoundEffects == 1 )
		return false;
	return cHDAudio::get().effectPlay( pId );
}

// HD: the belt drawn as a tank track ("nastro"): state = direction * 4 + frame of the original
// (direction 0 stopped, 1 left, 2 right)
// HD direction of a conveyor: 0 stopped, 1 moving left, 2 moving right. NB the flag named
// CONVEYOR_MOVING_RIGHT actually moves the sprites to the LEFT (see obj_Conveyor_InFront: X += $FF)
int cCreep::hdBeltDir( byte pFlags ) {
	return !(pFlags & CONVEYOR_TURNED_ON) ? 0 : (pFlags & CONVEYOR_MOVING_RIGHT) ? 1 : 2;
}

void cCreep::hdConveyor( byte pObjectNumber, byte pFlags ) {
	int dir = hdBeltDir( pFlags );
	int frame = (mRoomAnim[pObjectNumber].mGfxID - 0x7E) & 3;
	cHDRenderer::get().objectSet( "nastro", mRoomObjects[pObjectNumber].objNumber,
		mRoomAnim[pObjectNumber].mX, mRoomAnim[pObjectNumber].mY, dir * 4 + frame );
}

// HD: the receiver chosen in the booth is marked as selected (state 3), the others idle (0)
void cCreep::hdTeleportReceivers( byte pObjectNumber, word pPtr, int pSelected ) {
	for( int i = 0; i < 16 && mMemory[ pPtr + 3 + i * 2 ]; ++i )
		cHDRenderer::get().objectSet( "ricevitore", pObjectNumber * 16 + i, 0, 0, i == pSelected ? 3 : 0, i + 2 );
}

// ---------------------------------------------------------------------------
// HD (0.73.0) Saved games and best times
//
// A saved game is data/save/games/<name>.sav: a short text header (castle, players, date,
// size) then the game block at 0x7800 as it is in memory (the whole castle in play, with the
// times at 0x7855). Best times are data/save/scores/<castle>.txt, one line a time:
// "player|NAM|seconds". Before 0.73.0 both went on SAVES_n.D64 disks: the games saved there
// are still listed and loaded, and the old best times are read when no text file exists.
// ---------------------------------------------------------------------------
#ifdef _WIN32
#include <direct.h>
#else
#include <dirent.h>
#include <sys/stat.h>
#endif
#include <ctime>

extern const char *gSavePath;

static const char *SAVE_MAGIC = "DRCREEP-HD-SAVE 1";

static void hdMakeDir( const std::string &pPath ) {
#ifdef _WIN32
	_mkdir( pPath.c_str() );
#else
	mkdir( pPath.c_str(), 0755 );
#endif
}

static std::string hdSaveDir()   { return std::string( gSavePath ) + "games/"; }
static std::string hdScoresDir() { return std::string( gSavePath ) + "scores/"; }

static std::vector<std::string> hdFilesWithExt( const std::string &pDir, const std::string &pExt ) {
	std::vector<std::string> out;
#ifdef _WIN32
	WIN32_FIND_DATAA fd;
	HANDLE h = FindFirstFileA( ( pDir + "*" + pExt ).c_str(), &fd );
	if( h != INVALID_HANDLE_VALUE ) {
		do {
			if( !( fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY ) )
				out.push_back( fd.cFileName );
		} while( FindNextFileA( h, &fd ) );
		FindClose( h );
	}
#else
	if( DIR *d = opendir( pDir.c_str() ) ) {
		while( dirent *e = readdir( d ) ) {
			std::string n = e->d_name;
			if( n.size() > pExt.size() && n.compare( n.size() - pExt.size(), pExt.size(), pExt ) == 0 )
				out.push_back( n );
		}
		closedir( d );
	}
#endif
	return out;
}

// Only letters, digits, spaces, '-' and '_' in a file name; no spaces at the ends
static std::string hdSafeName( const std::string &pName ) {
	std::string n;
	for( char c : pName )
		if( isalnum( (unsigned char) c ) || c == ' ' || c == '-' || c == '_' )
			n += c;
	while( !n.empty() && n.back() == ' ' ) n.pop_back();
	while( !n.empty() && n.front() == ' ' ) n.erase( 0, 1 );
	return n;
}

struct sHDSave {
	std::string file, name, castle, date;
	int players = 1;
	bool legacy = false;					// on a SAVES_n.D64 disk (before 0.73.0)
};

static bool hdSaveHeader( const std::string &pFile, sHDSave &pSave, size_t *pSize = nullptr, std::ifstream *pStream = nullptr ) {
	std::ifstream local;
	std::ifstream &f = pStream ? *pStream : local;
	f.open( pFile.c_str(), std::ios::binary );
	std::string line;
	if( !f || !std::getline( f, line ) || line != SAVE_MAGIC )
		return false;
	size_t size = 0;
	while( std::getline( f, line ) ) {
		if( line == "data" ) {
			if( pSize ) *pSize = size;
			return size > 0;
		}
		size_t sp = line.find( ' ' );
		if( sp == std::string::npos ) continue;
		std::string k = line.substr( 0, sp ), v = line.substr( sp + 1 );
		if( k == "castle" ) pSave.castle = v;
		else if( k == "players" ) pSave.players = atoi( v.c_str() );
		else if( k == "date" ) pSave.date = v;
		else if( k == "size" ) size = (size_t) atol( v.c_str() );
	}
	return false;
}

// Wait until no key or button of the dialogs is held, so it does not act on the screen below
bool cCreep::dialogWaitRelease() {
	for( int i = 0; i < 200 && !mQuit; ++i ) {
		interruptWait( 1 );
		hw_Update();
		KeyboardJoystickMonitor( 0 );
		sPlayerInput *p0 = mInput->inputGet( 0 ), *p1 = mInput->inputGet( 1 );
		if( !mJoyButtonState && !p0->mButton && !p1->mButton && !p0->mDoor && !p1->mDoor )
			break;
	}
	mRestorePressed = false;
	mRunStopPressed = false;
	mJoyButtonState = 0;
	mInput->keyRawGet();
	return !mQuit;
}

// Save the game in play: the name proposed is castle, players, date and time; it can be edited
bool cCreep::gameSaveHD() {
	cHDRenderer &hd = cHDRenderer::get();
	const bool arrows = mInput->arrowsP1();
	mInput->arrowsP1Set( true );
	mInput->inputClear();

	char when[32];
	time_t now = time( nullptr );
	strftime( when, sizeof( when ), "%Y-%m-%d %H-%M", localtime( &now ) );
	const int players = mMemory[ 0x7812 ] ? 2 : 1;
	std::string text = mCastle->nameGet() + ( players == 2 ? " 2P " : " 1P " ) + when;
	const std::string help = "Enter: save    Esc: cancel    (gamepad: Cross / Share)";

	bool save = false;
	for( ;; ) {
		hd.dialogInput( "Save game", text, help );
		interruptWait( 1 );
		hw_Update();
		KeyboardJoystickMonitor( 0 );
		if( mQuit ) break;
		if( mRestorePressed ) break;

		const Uint8 *ks = SDL_GetKeyboardState( nullptr );
		const bool kbAction = ks[ SDL_SCANCODE_SPACE ] || ks[ SDL_SCANCODE_LCTRL ] || ks[ SDL_SCANCODE_RCTRL ] || ks[ SDL_SCANCODE_KP_0 ];
		if( mJoyButtonState && !kbAction && !hdSafeName( text ).empty() ) { save = true; break; }	// pad A

		byte key = mInput->keyRawGet();
		if( key == 0x0D ) {
			if( !hdSafeName( text ).empty() ) { save = true; break; }
		} else if( key == 8 ) {
			if( !text.empty() ) text.pop_back();
		} else if( key >= 0x20 && key < 0x7F && text.size() < 40 )
			text += (char) key;
	}

	bool ok = false;
	std::string name = hdSafeName( text );
	if( save ) {
		hdMakeDir( gSavePath );
		hdMakeDir( hdSaveDir() );
		writeLEWord( &mMemory[ 0x7855 ], (word) mPlayersTime[0].mSeconds );
		writeLEWord( &mMemory[ 0x7857 ], (word) mPlayersTime[1].mSeconds );
		const size_t size = readLEWord( &mMemory[ 0x7800 ] );
		char date[32];
		strftime( date, sizeof( date ), "%Y-%m-%d %H:%M", localtime( &now ) );
		std::ofstream f( ( hdSaveDir() + name + ".sav" ).c_str(), std::ios::binary );
		if( f && size > 0 && size <= 0x2000 ) {
			f << SAVE_MAGIC << "\n" << "castle " << mCastle->nameGet() << "\n" << "players " << players << "\n"
			  << "date " << date << "\n" << "size " << size << "\n" << "data\n";
			f.write( (const char *) &mMemory[ 0x7800 ], (std::streamsize) size );
			ok = (bool) f;
		}
	}

	hd.dialogOff();
	dialogWaitRelease();
	mInput->arrowsP1Set( arrows );
	DisableSpritesAndStopSound();
	if( save ) {
		if( ok ) {
			hd.toastShow( hdLang::T( "Game saved: " ) + name, 3000 );
			g_Steam.SetAchievement( eAchievement_SavedGame );
		} else
			hd.toastShow( hdLang::T( "The game could not be saved" ), 3000 );
	}
	mScreen->bitmapRedrawSet();
	return ok;
}

bool cCreep::castleSelectByName( const std::string &pName ) {
	std::string want = pName;
	for( auto &c : want ) c = (char) tolower( (unsigned char) c );
	for( int i = 0; i < 0x40; ++i ) {
		cCastleInfo *castle = mCastleManager->castleInfoGet( i );
		if( !castle )
			break;
		std::string n = castle->nameGet();
		for( auto &c : n ) c = (char) tolower( (unsigned char) c );
		if( n == want )
			return ChangeLevel( 0x10 + i * 4 );
	}
	return false;
}

// (0.75.0, user) F1 on the title: the castles are chosen at a crossroads, on a grotesque
// signpost with one board per castle. Up/Down move along the post, the chosen board lights up;
// action confirms and the player walks up the road into the black forest before the title
// comes back with the new castle. Returns true when the castle changed.
bool cCreep::castleSelectHD() {
	cHDRenderer &hd = cHDRenderer::get();
	struct sChoice { std::string key; int index; };
	std::vector<sChoice> list;
	for( const auto &key : hd.bivioOrder() )
		for( int i = 0; i < 0x40; ++i ) {
			cCastleInfo *castle = mCastleManager->castleInfoGet( i );
			if( !castle ) break;
			std::string n = castle->nameGet();
			for( auto &c : n ) c = (char) tolower( (unsigned char) c );
			if( n == key ) { list.push_back( { key, i } ); break; }
		}
	if( list.empty() ) {						// no HD pack, or other castles: the old menu
		mOptionsNoCastles = false;
		optionsMenu();
		return mCastleChanged == 1;
	}
	const bool arrows = mInput->arrowsP1();
	mInput->arrowsP1Set( true );
	mInput->inputClear();
	std::string loaded = mCastle ? mCastle->nameGet() : "";
	for( auto &c : loaded ) c = (char) tolower( (unsigned char) c );
	int sel = 0;
	for( size_t k = 0; k < list.size(); ++k )
		if( list[k].key == loaded ) sel = (int) k;

	dialogWaitRelease();
	int chosen = -1, held = 0;
	Uint32 next = 0;
	for( ;; ) {
		hd.bivioSet( true, list[sel].key, loaded );
		interruptWait( 1 );
		hw_Update();
		KeyboardJoystickMonitor( 0 );
		if( mQuit || mRestorePressed ) break;
		sPlayerInput *p0 = mInput->inputGet( 0 ), *p1 = mInput->inputGet( 1 );
		if( p0->mDoor || p1->mDoor ) break;				// pad Circle / E: back
		byte key = mInput->keyRawGet();
		if( mJoyButtonState || key == 0x0D ) { chosen = sel; break; }
		const int dir = ( p0->mUp || p1->mUp || p0->mLeft || p1->mLeft ) ? -1 :
		                ( p0->mDown || p1->mDown || p0->mRight || p1->mRight ) ? 1 : 0;
		const Uint32 t = SDL_GetTicks();
		if( dir == 0 ) held = 0;
		else if( held != dir || t >= next ) {
			next = t + ( held != dir ? 380 : 110 );
			held = dir;
			sel = ( sel + dir + (int) list.size() ) % (int) list.size();
		}
	}
	mRestorePressed = false;

	bool changed = false;
	if( chosen >= 0 ) {
		// (0.75.1, user: no walking figure) the chosen board stays lit for a moment
		const Uint32 t0 = SDL_GetTicks();
		while( SDL_GetTicks() - t0 < 450 && !mQuit ) {
			hd.bivioSet( true, list[chosen].key, loaded, 0 );
			interruptWait( 1 );
			hw_Update();
		}
		mRestorePressed = false;
		if( list[chosen].key != loaded ) {
			changed = ChangeLevel( 0x10 + list[chosen].index * 4 );
			if( changed ) mCastleChanged = 1;
		}
	}
	hd.bivioSet( false );
	dialogWaitRelease();
	mInput->arrowsP1Set( arrows );
	DisableSpritesAndStopSound();
	mScreen->bitmapRedrawSet();
	return changed;
}

// Choose a saved game from the list and load it. Returns true when a game was loaded (it
// starts as a game loaded from the original menu: mSaveGameLoaded, no best times).
bool cCreep::gameLoadHD() {
	cHDRenderer &hd = cHDRenderer::get();
	const bool arrows = mInput->arrowsP1();
	mInput->arrowsP1Set( true );
	mInput->inputClear();

	std::vector<sHDSave> saves;
	for( const auto &fn : hdFilesWithExt( hdSaveDir(), ".sav" ) ) {
		sHDSave s;
		if( !hdSaveHeader( hdSaveDir() + fn, s ) )
			continue;
		s.file = hdSaveDir() + fn;
		s.name = fn.substr( 0, fn.size() - 4 );
		saves.push_back( s );
	}
	std::sort( saves.begin(), saves.end(), []( const sHDSave &a, const sHDSave &b ) {
		return a.date != b.date ? a.date > b.date : a.name < b.name; } );
	for( const auto &n : mCastleManager->positionNames() ) {
		sHDSave s;
		s.name = n;
		s.legacy = true;
		saves.push_back( s );
	}

	std::vector<cHDRenderer::sDialogItem> items;
	for( const auto &s : saves ) {
		cHDRenderer::sDialogItem it;
		it.name = s.name;
		if( s.legacy )
			it.detail = hdLang::T( "old save, loads in " ) + mCastle->nameGet();
		else {
			// (0.73.1) only what the name does not already say (the proposed name has it all)
			std::string low = s.name, castle = s.castle;
			for( auto &c : low ) c = (char) tolower( (unsigned char) c );
			for( auto &c : castle ) c = (char) tolower( (unsigned char) c );
			const std::string pl = s.players == 2 ? "2p" : "1p";
			std::vector<std::string> parts;
			if( low.find( castle ) == std::string::npos ) parts.push_back( s.castle );
			if( low.find( pl ) == std::string::npos ) parts.push_back( s.players == 2 ? "2P" : "1P" );
			if( low.find( s.date.substr( 0, 10 ) ) == std::string::npos ) parts.push_back( s.date );
			for( size_t k = 0; k < parts.size(); ++k )
				it.detail += ( k ? "  " : "" ) + parts[k];
		}
		items.push_back( it );
	}
	const std::string help = "Up/Down: choose    Enter: load    Esc: cancel    (gamepad: Cross / Circle)";

	int sel = 0, chosen = -1, held = 0;
	Uint32 next = 0;
	for( ;; ) {
		hd.dialogList( "Load game", items, sel, help );
		interruptWait( 1 );
		hw_Update();
		KeyboardJoystickMonitor( 0 );
		if( mQuit || mRestorePressed ) break;
		sPlayerInput *p0 = mInput->inputGet( 0 ), *p1 = mInput->inputGet( 1 );
		if( p0->mDoor || p1->mDoor ) break;				// pad B / E: back
		byte key = mInput->keyRawGet();
		if( ( mJoyButtonState || key == 0x0D ) && !items.empty() ) { chosen = sel; break; }
		if( items.empty() && ( mJoyButtonState || key == 0x0D ) ) break;

		const int dir = ( p0->mUp || p1->mUp ) ? -1 : ( p0->mDown || p1->mDown ) ? 1 : 0;
		const Uint32 t = SDL_GetTicks();
		if( dir == 0 ) held = 0;
		else if( held != dir || t >= next ) {
			next = t + ( held != dir ? 380 : 90 );
			held = dir;
			sel = std::max( 0, std::min( (int) items.size() - 1, sel + dir ) );
		}
	}

	bool ok = false;
	if( chosen >= 0 ) {
		const sHDSave &s = saves[ chosen ];
		if( s.legacy ) {
			ok = mCastleManager->positionLoad( s.name, &mMemory[ 0x7800 ] );
		} else {
			std::ifstream f;
			sHDSave h;
			size_t size = 0;
			if( hdSaveHeader( s.file, h, &size, &f ) && size <= 0x2000 ) {
				std::vector<char> buf( size );
				if( f.read( buf.data(), (std::streamsize) size ) && castleSelectByName( h.castle ) ) {
					memcpy( &mMemory[ 0x7800 ], buf.data(), size );
					ok = true;
				}
			}
		}
		if( ok ) {
			g_Steam.SetAchievement( eAchievement_RestoredGame );
			mSaveGameLoaded = 1;
			mPlayersTime[0].mSeconds = readLEWord( &mMemory[ 0x7855 ] );
			mPlayersTime[1].mSeconds = readLEWord( &mMemory[ 0x7857 ] );
		}
	}

	hd.dialogOff();
	dialogWaitRelease();
	mInput->arrowsP1Set( arrows );
	DisableSpritesAndStopSound();
	if( chosen >= 0 )
		hd.toastShow( ok ? hdLang::T( "Game loaded: " ) + saves[ chosen ].name : hdLang::T( "The game could not be loaded" ), 3000 );
	mScreen->bitmapRedrawSet();
	return ok;
}

// Best times of the castle in play: read when the castle changes
void cCreep::scoresEnsure() {
	if( !mCastle || mScoresCastle == mCastle->nameGet() )
		return;
	mScoresCastle = mCastle->nameGet();
	for( auto &pl : mHighScores )
		for( auto &e : pl )
			e = sHighScore();

	std::ifstream f( ( hdScoresDir() + mScoresCastle + ".txt" ).c_str() );
	if( f ) {
		int count[2] = { 0, 0 };
		std::string line;
		while( std::getline( f, line ) ) {
			// player|NAM|seconds
			if( line.size() < 7 || line[1] != '|' || line[5] != '|' )
				continue;
			int p = line[0] - '1';
			if( p < 0 || p > 1 || count[p] >= 11 )
				continue;
			sHighScore &e = mHighScores[p][ count[p]++ ];
			for( int i = 0; i < 3; ++i )
				e.mName[i] = (unsigned char) line[2 + i];
			e.mTime.mSeconds = (size_t) atol( line.c_str() + 6 );
		}
		return;
	}

	// before 0.73.0: the file 'Y' + castle on the save disks, a copy of mHighScores as it was in
	// memory; read only when its size matches this build
	std::vector<byte> buf( 0x2000, 0 );
	if( mCastleManager->scoresLoad( mScoresCastle, buf.data() ) ) {
		sHighScore old[2][11];
		memcpy( (void *) old, buf.data(), sizeof( old ) );
		bool sane = true;
		for( auto &pl : old )
			for( auto &e : pl )
				if( e.mTime.mSeconds > 360000 ) sane = false;
		if( sane )
			memcpy( (void *) mHighScores, old, sizeof( old ) );
	}
}

void cCreep::scoresSaveHD() {
	if( !mCastle )
		return;
	hdMakeDir( gSavePath );
	hdMakeDir( hdScoresDir() );
	std::ofstream f( ( hdScoresDir() + mCastle->nameGet() + ".txt" ).c_str() );
	if( !f )
		return;
	for( int p = 0; p < 2; ++p )
		for( const auto &e : mHighScores[p] ) {
			if( e.mName[0] == 0xFF || e.mTime.mSeconds == 0 )
				continue;
			f << ( p + 1 ) << '|';
			for( int i = 0; i < 3; ++i )
				f << (char) ( e.mName[i] >= 0x20 && e.mName[i] < 0x7F ? e.mName[i] : ' ' );
			f << '|' << e.mTime.mSeconds << "\n";
		}
}
