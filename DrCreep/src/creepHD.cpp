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
#include "hd/hdAudio.h"

// HD: the options menu is drawn by the renderer from the menu items and the game state
void cCreep::optionsMenuHD() {
	std::vector<cHDRenderer::sMenuEntry> items;
	for( int X = 0; X <= mMemory[ 0x239A ]; X += 4 ) {
		cHDRenderer::sMenuEntry e;
		e.action = (int8_t) mMemory[ 0xBA02 + X ];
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
	const bool hasCastles = mMemory[ 0x239A ] >= 0x10;
	if( mOptionsSetting < 0 ) {
		if( mJoyButtonState || ( mJoystickInput != 0 && mJoystickInput != 4 ) )
			return false;
		const byte cur = mOptionsMenuCurrentItem;
		if( mJoystickInput == 4 && cur == 0x0C )
			mOptionsSetting = 0;
		else if( mJoystickInput == 0 && cur == 0x10 ) {
			mOptionsSetting = 3;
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
		if( mOptionsSetting < 3 ) ++mOptionsSetting;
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
	else if( theme == "cripta" )      { pool = SOUND_HD_ROOM_DRIPS;  gapMin = 5000;  gapMax = 14000; first = 2000; }
	else if( theme == "clinica" )     { pool = SOUND_HD_ROOM_BUBBLE; gapMin = 9000;  gapMax = 20000; first = 3000; }
	else if( theme == "laboratorio" ) { pool = SOUND_HD_ROOM_SPARKS; gapMin = 7000;  gapMax = 18000; first = 2500; }
	else if( theme == "caldaia" )     { pool = SOUND_HD_ROOM_STEAM;  gapMin = 8000;  gapMax = 20000; first = 3000; }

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
	if( pool < 0 || now < mHdMoanNext )
		return;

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
	rows.push_back( { "Rooms explored", std::to_string( seen ) + " of " + std::to_string( total ) } );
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
