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

struct sPlayerInput {
    signed int			mJoystick;
	bool			 mRight, mLeft, mUp, mDown;
	bool			 mButton;
	bool			 mDoor;		// "door" key: joystick up+right (exit through an open door)

	// (0.73.0) Gamepad state, kept per source so the d-pad and the stick do not cancel each other
	bool			 mStick[4], mPad[4];	// left, right, up, down
	bool			 mTouch[4];				// (0.78.0) on-screen touch pad (Android)

	void padApply() {
		mLeft  = mStick[0] || mPad[0] || mTouch[0];
		mRight = mStick[1] || mPad[1] || mTouch[1];
		mUp    = mStick[2] || mPad[2] || mTouch[2];
		mDown  = mStick[3] || mPad[3] || mTouch[3];
	}

	sPlayerInput() {
        mJoystick = -1;
		clear();
	}

	void clear() {
		mRight = mLeft = mUp = mDown = mButton = mDoor = false;
		for( int i = 0; i < 4; ++i )
			mStick[i] = mPad[i] = mTouch[i] = false;
	}
};

class cCreep;

class cPlayerInput {
private:
	cEvent				 mEvent;
	sPlayerInput		 mInput[2];
	bool				 mRunStop,	mRestore, mF2, mF3, mF4, mF5, mReturnPressed;
	bool				 mFullscreen;
	byte				 mKeyPressed, mKeyPressedRaw;
	bool				 mArrowsP1;		// (0.73.0) arrows / right Ctrl / right Shift also drive player 1

	void		 KeyboardCheck();
	void		 KeyboardInputSet1( sPlayerInput *pInput );
	void		 KeyboardInputSet2( sPlayerInput *pInput );

    void         JoystickInputSet( sPlayerInput *pInput );

public:
				 cPlayerInput();
				~cPlayerInput();

	void		 inputCheck( bool pClearAll, cEvent pEvent );
	void		 inputClear();

	sPlayerInput		*inputGet( byte pNumber ) { 
		if( pNumber > 1 )
			return 0;

		return &mInput[ pNumber ];
	}

    void joystickSet( size_t pPlayer, int pJoyNumber );

	// (0.73.0) Player 1 uses W A S D; the arrow keys belong to player 2 only in a two-player game
	void arrowsP1Set( bool pOn ) {
		if( pOn == mArrowsP1 )
			return;
		mArrowsP1 = pOn;
		mInput[0].mLeft = mInput[0].mRight = mInput[0].mUp = mInput[0].mDown = mInput[0].mButton = mInput[0].mDoor = false;
		mInput[1].mLeft = mInput[1].mRight = mInput[1].mUp = mInput[1].mDown = mInput[1].mButton = mInput[1].mDoor = false;
	}
	bool arrowsP1() const { return mArrowsP1; }

	// (0.78.0) Touch controls (hdTouch): the pad and the Action / Door buttons drive player 1;
	// Menu and Back are one-shot F1 and Escape, a tap on the picture a key press (Space)
	enum eTouchKey { eTouchTap, eTouchMenu, eTouchBack };
	void touchKey( eTouchKey pKey ) {
		if( pKey == eTouchMenu )
			mRunStop = true;
		else if( pKey == eTouchBack )
			mRestore = true;
		else {
			mKeyPressed = SDL_SCANCODE_SPACE;
			mKeyPressedRaw = ' ';
		}
	}
	void touchSet( bool pLeft, bool pRight, bool pUp, bool pDown, bool pAction, bool pDoor, int pChanged ) {
		sPlayerInput &p = mInput[0];
		p.mTouch[0] = pLeft; p.mTouch[1] = pRight; p.mTouch[2] = pUp; p.mTouch[3] = pDown;
		p.padApply();
		if( pChanged == 4 ) p.mButton = pAction;
		if( pChanged == 5 ) p.mDoor = pDoor;
	}

#define retVal( C, X ) C ret = X; X = 0; return ret; 

	inline byte  keyGet()		 { retVal( byte, mKeyPressed ); mKeyPressedRaw = 0; }
	inline byte  keyRawGet()	 { retVal( byte, mKeyPressedRaw ); mKeyPressed = 0; }
	inline bool	 f2Get()		 { retVal( bool, mF2) }
	inline bool	 f3Get()		 { retVal( bool, mF3) }
	inline bool	 f4Get()		 { retVal( bool, mF4) }
	inline bool	 f5Get()		 { retVal( bool, mF5) }
	inline bool	 returnGet()	 { retVal( bool, mReturnPressed) }
	inline bool	 runStopGet()	 { retVal( bool, mRunStop) }
	inline bool	 restoreGet()	 { retVal( bool, mRestore) }
	inline bool	 fullscreenGet() { retVal( bool, mFullscreen ) }
};
