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
 *  Player Input
 *  ------------------------------------------
 */

#include "stdafx.h"
#include "playerInput.h"
#include "creep.h"
#include "vic-ii/screen.h"
#include "hd/hdRenderer.h"
#include "hd/hdAudio.h"
#include "hd/hdLang.h"


cPlayerInput::cPlayerInput() {

	mKeyPressed = 0;
	mKeyPressedRaw = 0;

	mRunStop = false;
	mRestore = false;
	mF2 = false;
	mF3 = false;
	mF4 = false;
	mF5 = false;
	mReturnPressed = false;
	mArrowsP1 = true;
}

cPlayerInput::~cPlayerInput() {

}

void cPlayerInput::inputClear() {
	mInput[0].clear();
	mInput[1].clear();

	mKeyPressed = 0;
	mKeyPressedRaw = 0;

	mF2 = false;
	mF3 = false;
	mF4 = false;
	mF5 = false;
	mRunStop = false;
	mRestore = false;
	mReturnPressed = false;
}

void cPlayerInput::joystickSet( size_t pPlayer, int pJoystickNumber ) {

    if( pJoystickNumber == -1 ) {
        mInput[pPlayer].mJoystick = 0;
        return;
    }

    if( mInput[pPlayer].mJoystick != 0 ) {
        mInput[pPlayer].mJoystick = 0;
        return;
    }

    if( pJoystickNumber >= SDL_NumJoysticks() )
        return;

    SDL_JoystickEventState(SDL_ENABLE);
}

void cPlayerInput::inputCheck( bool pClearAll, cEvent pEvent ) {

	if (pEvent.mType == eEvent_JoyStickDisconnect) {
		
		if(mInput[0].mJoystick == pEvent.mSourceID)
			mInput[0].mJoystick = -1;

		if (mInput[1].mJoystick == pEvent.mSourceID)
			mInput[1].mJoystick = -1;
	}

	if (pEvent.mType >= eEvent_JoyStickStart && pEvent.mType <= eEvent_JoyStickEnd) {
		
		if (g_Window.ControllerIsFree(pEvent.mSourceID)) {
			g_Window.ControllerRemoveFree(pEvent.mSourceID);

			if (mInput[0].mJoystick == -1) {
				mInput[0].mJoystick = pEvent.mSourceID;

			} else if (mInput[1].mJoystick == -1) {
				mInput[1].mJoystick = pEvent.mSourceID;
			}
		}
	}

	if(pClearAll)
		inputClear();

	mEvent = pEvent;

	KeyboardCheck();
   
	KeyboardInputSet1( &mInput[ 0 ] );
	KeyboardInputSet2(&mInput[1]);

	if (mInput[0].mJoystick != -1)
        JoystickInputSet( &mInput[0] );
   
	if (mInput[1].mJoystick != -1)
        JoystickInputSet( &mInput[1] );

	return;
}

void cPlayerInput::KeyboardCheck() {

	// Key Released
	if( mEvent.mType == eEvent_KeyUp ) {

		switch( mEvent.mButton ) {
			case SDL_SCANCODE_RETURN:
				mReturnPressed = false;
				mKeyPressed = 0;
				mKeyPressedRaw = 0x0D;
				break;

			case SDL_SCANCODE_F1:
				mRunStop = false;
				break;

			case SDL_SCANCODE_F2:
				mF2 = false;
				break;

			case SDL_SCANCODE_F3:
				mF3 = false;
				break;

			case SDL_SCANCODE_F4:
				mF4 = false;
				break;

			case SDL_SCANCODE_F5:
				mF5 = false;
				break;

			case SDL_SCANCODE_ESCAPE:
			case SDL_SCANCODE_AC_BACK:		// (0.78.0) Android Back = Escape
				mRestore = false;
				break;

			default:
				mKeyPressed = 0;

				if (mKeyPressed >= SDL_SCANCODE_A && mKeyPressed <= SDL_SCANCODE_Z)
					mKeyPressedRaw = 'A' + (mKeyPressed - 4);

				if (mKeyPressed >= SDL_SCANCODE_1 && mKeyPressed <= SDL_SCANCODE_9)
					mKeyPressedRaw = '1' + (mKeyPressed - 30);

				if (mKeyPressed == SDL_SCANCODE_0)
					mKeyPressedRaw = '0';

				if (mKeyPressed == SDL_SCANCODE_RETURN)
					mKeyPressedRaw = 0x0D;

				if (mKeyPressed == SDL_SCANCODE_BACKSPACE)
					mKeyPressedRaw = 8;

				// (0.73.0) save names
				if (mKeyPressed == SDL_SCANCODE_SPACE)
					mKeyPressedRaw = ' ';

				if (mKeyPressed == SDL_SCANCODE_KP_MINUS)
					mKeyPressedRaw = '-';
				break;
		}

		return;
	}

	// Key Pressed
	if( mEvent.mType == eEvent_KeyDown ) {

		switch( mEvent.mButton ) {
			case SDL_SCANCODE_RETURN:
				mReturnPressed = true;
				mKeyPressed = mEvent.mButton;
				mKeyPressedRaw = 0x0D;
				break;

			case SDL_SCANCODE_F1:
				mRunStop = true;
				break;

			case SDL_SCANCODE_F2:
				mF2 = true;
				break;

			case SDL_SCANCODE_F3:
				mF3 = true;
				break;
			
			case SDL_SCANCODE_F4:
				mF4 = true;
				break;

			case SDL_SCANCODE_F5:
				mF5 = true;
				break;

			case SDL_SCANCODE_ESCAPE:
			case SDL_SCANCODE_AC_BACK:
				mRestore = true;
				break;

			case SDL_SCANCODE_F6: {			// HD: music off / all sound off / all on
				static const char *msg[3] = { "Sound on", "Music off", "Sound off" };
				cHDRenderer::get().toastShow( hdLang::T( msg[ cHDAudio::get().muteCycle() ] ) );
				break;
			}

			case SDL_SCANCODE_F9:			// (0.72.0) HD: frame timing on / off
				cHDRenderer::get().perfToggle();
				break;

			case SDL_SCANCODE_F10:
				g_Creep.screenGet()->fullscreenToggle();
				break;

			case SDL_SCANCODE_EQUALS:
				g_Window.WindowIncrease();
				g_Creep.screenGet()->bitmapRedrawSet();
				g_Creep.screenGet()->refresh();
				break;

			case SDL_SCANCODE_MINUS:
				g_Window.WindowDecrease();
				g_Creep.screenGet()->bitmapRedrawSet();
				g_Creep.screenGet()->refresh();
				break;

			default:
				mKeyPressed = mEvent.mButton;

				if (mKeyPressed >= SDL_SCANCODE_A && mKeyPressed <= SDL_SCANCODE_Z)
					mKeyPressedRaw = 'A' + (mKeyPressed - 4);

				if (mKeyPressed >= SDL_SCANCODE_1 && mKeyPressed <= SDL_SCANCODE_9)
					mKeyPressedRaw = '1' + (mKeyPressed - 30);

				if (mKeyPressed == SDL_SCANCODE_0)
					mKeyPressedRaw = '0';

				if (mKeyPressed == SDL_SCANCODE_RETURN)
					mKeyPressedRaw = 0x0D;

				if (mKeyPressed == SDL_SCANCODE_BACKSPACE)
					mKeyPressedRaw = 8;

				// (0.73.0) save names
				if (mKeyPressed == SDL_SCANCODE_SPACE)
					mKeyPressedRaw = ' ';

				if (mKeyPressed == SDL_SCANCODE_KP_MINUS)
					mKeyPressedRaw = '-';

				break;
		}
	}

}

void cPlayerInput::JoystickInputSet( sPlayerInput *pInput ) {

	if (pInput->mJoystick != mEvent.mSourceID)
		return;

	// (0.73.0) Only SDL game controller events arrive here (see cWindow::EventCheck), so the
	// buttons are the standard layout whatever the pad: A = Cross, B = Circle, X = Square,
	// Y = Triangle on a PlayStation controller.
	if (mEvent.mType == eEvent_JoyButtonDown || mEvent.mType == eEvent_JoyButtonUp) {
		const bool down = (mEvent.mType == eEvent_JoyButtonDown);

		switch (mEvent.mButton) {
		case SDL_CONTROLLER_BUTTON_A:				// action
			pInput->mButton = down;
			break;

		case SDL_CONTROLLER_BUTTON_B:				// exit through an open door
			pInput->mDoor = down;
			break;

		case SDL_CONTROLLER_BUTTON_X:				// F2: load a game (map), controls (title)
			mF2 = down;
			break;

		case SDL_CONTROLLER_BUTTON_Y:				// Enter
			mReturnPressed = down;
			mKeyPressed = down ? SDL_SCANCODE_RETURN : 0;
			mKeyPressedRaw = down ? 0x0D : 0;
			break;

		case SDL_CONTROLLER_BUTTON_START:			// F1: options, pause, save (map)
			mRunStop = down;
			break;

		case SDL_CONTROLLER_BUTTON_BACK:			// Escape
			mRestore = down;
			break;

		case SDL_CONTROLLER_BUTTON_DPAD_LEFT:	pInput->mPad[0] = down; pInput->padApply(); break;
		case SDL_CONTROLLER_BUTTON_DPAD_RIGHT:	pInput->mPad[1] = down; pInput->padApply(); break;
		case SDL_CONTROLLER_BUTTON_DPAD_UP:		pInput->mPad[2] = down; pInput->padApply(); break;
		case SDL_CONTROLLER_BUTTON_DPAD_DOWN:	pInput->mPad[3] = down; pInput->padApply(); break;

		case SDL_CONTROLLER_BUTTON_LEFTSHOULDER:
			if (!down) {
				g_Window.WindowDecrease();
				g_Creep.screenGet()->bitmapRedrawSet();
				g_Creep.screenGet()->refresh();
			}
			break;

		case SDL_CONTROLLER_BUTTON_RIGHTSHOULDER:
			if (!down) {
				g_Window.WindowIncrease();
				g_Creep.screenGet()->bitmapRedrawSet();
				g_Creep.screenGet()->refresh();
			}
			break;

		default:
			break;
		}
		return;
	}

	if (mEvent.mType != eEvent_JoyMovement)
		return;

	// Left stick, with a small hysteresis so a stick resting near the threshold does not flicker
	const int v = mEvent.mJoyAxis;
	if (mEvent.mButton == SDL_CONTROLLER_AXIS_LEFTX) {
		bool &l = pInput->mStick[0], &r = pInput->mStick[1];
		l = l ? (v < -6000) : (v < -12000);
		r = r ? (v >  6000) : (v >  12000);
		pInput->padApply();
	}
	else if (mEvent.mButton == SDL_CONTROLLER_AXIS_LEFTY) {
		bool &u = pInput->mStick[2], &d = pInput->mStick[3];
		u = u ? (v < -6000) : (v < -12000);
		d = d ? (v >  6000) : (v >  12000);
		pInput->padApply();
	}
}

// (0.73.0) Player 1: W A S D, Space / left Ctrl = action, E = door.
// While player 1 plays alone (and in the menus) the arrows, right Ctrl and right Shift drive
// player 1 too; in a two-player game they belong to player 2.
void cPlayerInput::KeyboardInputSet1( sPlayerInput *pInput ) {

	if( mEvent.mType != eEvent_KeyDown && mEvent.mType != eEvent_KeyUp )
		return;

	const bool pressed = ( mEvent.mType == eEvent_KeyDown );

	switch( mEvent.mButton ) {
		case SDL_SCANCODE_SPACE:
		case SDL_SCANCODE_LCTRL:	pInput->mButton = pressed;	break;
		case SDL_SCANCODE_A:		pInput->mLeft = pressed;	break;
		case SDL_SCANCODE_D:		pInput->mRight = pressed;	break;
		case SDL_SCANCODE_S:		pInput->mDown = pressed;	break;
		case SDL_SCANCODE_W:		pInput->mUp = pressed;		break;
		case SDL_SCANCODE_E:		pInput->mDoor = pressed;	break;

		case SDL_SCANCODE_RCTRL:	if( mArrowsP1 ) pInput->mButton = pressed;	break;
		case SDL_SCANCODE_LEFT:		if( mArrowsP1 ) pInput->mLeft = pressed;	break;
		case SDL_SCANCODE_RIGHT:	if( mArrowsP1 ) pInput->mRight = pressed;	break;
		case SDL_SCANCODE_DOWN:		if( mArrowsP1 ) pInput->mDown = pressed;	break;
		case SDL_SCANCODE_UP:		if( mArrowsP1 ) pInput->mUp = pressed;		break;
		case SDL_SCANCODE_RSHIFT:	if( mArrowsP1 ) pInput->mDoor = pressed;	break;

		default:
			break;
	}
}

// Player 2: numeric keypad 8 4 2 6, keypad 0 = action, keypad 9 = door; in a two-player game
// also the arrows, right Ctrl = action and right Shift = door. On the title screen key 2
// works as player 2's action too (keyboards without a keypad).
void cPlayerInput::KeyboardInputSet2( sPlayerInput *pInput ) {

	if( mEvent.mType != eEvent_KeyDown && mEvent.mType != eEvent_KeyUp )
		return;

	const bool pressed = ( mEvent.mType == eEvent_KeyDown );

	switch( mEvent.mButton ) {
		case SDL_SCANCODE_KP_0:		pInput->mButton = pressed;	break;
		case SDL_SCANCODE_KP_4:		pInput->mLeft = pressed;	break;
		case SDL_SCANCODE_KP_6:		pInput->mRight = pressed;	break;
		case SDL_SCANCODE_KP_2:		pInput->mDown = pressed;	break;
		case SDL_SCANCODE_KP_8:		pInput->mUp = pressed;		break;
		case SDL_SCANCODE_KP_9:		pInput->mDoor = pressed;	break;

		case SDL_SCANCODE_2:		if( mArrowsP1 ) pInput->mButton = pressed;	break;

		case SDL_SCANCODE_RCTRL:	if( !mArrowsP1 ) pInput->mButton = pressed;	break;
		case SDL_SCANCODE_LEFT:		if( !mArrowsP1 ) pInput->mLeft = pressed;	break;
		case SDL_SCANCODE_RIGHT:	if( !mArrowsP1 ) pInput->mRight = pressed;	break;
		case SDL_SCANCODE_DOWN:		if( !mArrowsP1 ) pInput->mDown = pressed;	break;
		case SDL_SCANCODE_UP:		if( !mArrowsP1 ) pInput->mUp = pressed;		break;
		case SDL_SCANCODE_RSHIFT:	if( !mArrowsP1 ) pInput->mDoor = pressed;	break;

		default:
			break;
	}
}
