/*
*  The Castles of Dr. Creep
*  ------------------------
*
*  Copyright (C) 2008-2016 Robert Crossfield <robcrossfield@gmail.com>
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
*/

#include "stdafx.h"
#include "creep.h"
#include "hd/hdTouch.h"

// (0.78.1) Android (and the touch test on a PC): always full screen, the game never resizes
// or restores the window (the phone screen is the window)
static bool fixedScreen() {
#ifdef __ANDROID__
	return true;
#else
	return getenv( "DRCREEP_TOUCH" ) != 0;
#endif
}

cWindow::cWindow() {

	mOriginalResolution.mWidth = 366;
	mOriginalResolution.mHeight = 272;

	mWindow_Multiplier = mWindow_MultiplierPrevious = 2;

	mScreenSize.mWidth = mOriginalResolution.mWidth;
	mScreenSize.mHeight = mOriginalResolution.mHeight;

	mWindowMode = true;
	mWindow = 0;

}

cWindow::~cWindow() {

	SDL_DestroyRenderer(mRenderer);
	SDL_DestroyWindow(mWindow);

	SDL_Quit();
}

bool cWindow::InitWindow(const std::string& pWindowTitle) {

	cHDTouch::get().init();					// (0.78.0) touch controls: hints before SDL_Init
	startLog("SDL init");
	if (SDL_Init(SDL_INIT_VIDEO | SDL_INIT_AUDIO | SDL_INIT_JOYSTICK | SDL_INIT_GAMECONTROLLER ) != 0) {
		// (0.74.1) without audio or pads the game still runs: retry with video only
		startLog("SDL init failed: %s - retrying with video only", SDL_GetError());
		if (SDL_Init(SDL_INIT_VIDEO) == 0)
			goto sdlReady;
		startLog("SDL video init failed: %s", SDL_GetError());
		SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_ERROR, "The Castles of Dr. Creep", SDL_GetError(), NULL);
		std::cout << "Failed to initialise SDL\n";
		exit(1);
		return false;
	}

sdlReady:
	CalculateWindowSize();
	startLog("window %dx%d", GetWindowSize().mWidth, GetWindowSize().mHeight);

	const Uint32 fixedFlag = fixedScreen() ? SDL_WINDOW_FULLSCREEN_DESKTOP : 0;
	if( fixedFlag ) mWindowMode = false;
	mWindow = SDL_CreateWindow(pWindowTitle.c_str(), SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED, GetWindowSize().mWidth, GetWindowSize().mHeight, SDL_WINDOW_SHOWN | SDL_WINDOW_RESIZABLE | fixedFlag );
	if (!mWindow) {
		startLog("window failed: %s", SDL_GetError());
		SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_ERROR, "The Castles of Dr. Creep", SDL_GetError(), NULL);
		std::cout << "Failed to create window\n";
		exit(1);
		return false;
	}

	// Hardware renderer when available (needed for smooth HD graphics), software as fallback
	mRenderer = SDL_CreateRenderer(mWindow, -1, SDL_RENDERER_ACCELERATED);
	if (!mRenderer)
		mRenderer = SDL_CreateRenderer(mWindow, -1, SDL_RENDERER_SOFTWARE);
	if (!mRenderer) {
		startLog("renderer failed: %s", SDL_GetError());
		SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_ERROR, "The Castles of Dr. Creep", SDL_GetError(), NULL);
		std::cout << "Failed to create rendered\n";
		exit(1);
		return false;
	}

	{
		SDL_RendererInfo info;
		if (SDL_GetRendererInfo(mRenderer, &info) == 0)
			startLog("renderer %s (%s)", info.name, (info.flags & SDL_RENDERER_ACCELERATED) ? "accelerated" : "software");
	}
	SDL_RenderSetLogicalSize(mRenderer, 366, 272);
	SDL_SetHint(SDL_HINT_RENDER_SCALE_QUALITY, 0);
	SetCursor();

	for (int id = 0; id < SDL_NumJoysticks(); ++id) {
		if (SDL_IsGameController(id)) {
			
			ControllerAdd(id);
		}
	}

#if defined(__EMSCRIPTEN__)
	// (web) a page may go full screen only after a key or a click: start as the largest
	// whole multiple of the picture that fits the browser page (F10: full screen)
	{
		int pw = EM_ASM_INT({ return window.innerWidth; }), ph = EM_ASM_INT({ return window.innerHeight; });
		int m = 1;
		while( (int) mOriginalResolution.mWidth * ( m + 1 ) <= pw && (int) mOriginalResolution.mHeight * ( m + 1 ) <= ph )
			++m;
		SetWindowSize( m );
	}
#elif !defined(_DEBUG)
	SetFullScreen();
#endif

	return true;
}

void cWindow::EventCheck() {

	SDL_Event SysEvent;

	while (SDL_PollEvent(&SysEvent)) {

		cEvent Event;
		cHDTouch::get().event(SysEvent);		// (0.78.0) touch controls

		switch (SysEvent.type) {
		case SDL_KEYDOWN:
			Event.mType = eEvent_KeyDown;
			Event.mButton = SysEvent.key.keysym.scancode;
			break;

		case SDL_KEYUP:
			Event.mType = eEvent_KeyUp;
			Event.mButton = SysEvent.key.keysym.scancode;
			break;

		case SDL_MOUSEMOTION:
			Event.mType = eEvent_MouseMove;
			Event.mPosition = cPosition(SysEvent.motion.x, SysEvent.motion.y);
			break;

		case SDL_MOUSEBUTTONDOWN:

			switch (SysEvent.button.button) {
			default:
				break;

			case 1:
				Event.mType = eEvent_MouseLeftDown;
				Event.mButton = 1;
				break;

			case 3:
				Event.mType = eEvent_MouseRightDown;
				Event.mButton = 3;
				break;
			}

			Event.mPosition = cPosition(SysEvent.motion.x, SysEvent.motion.y);
			Event.mButtonCount = SysEvent.button.clicks;
			break;

		case SDL_MOUSEBUTTONUP:

			switch (SysEvent.button.button) {
			default:
				break;

			case 1:
				Event.mType = eEvent_MouseLeftUp;
				Event.mButton = 1;
				break;

			case 3:
				Event.mType = eEvent_MouseRightUp;
				Event.mButton = 3;
				break;
			}

			Event.mPosition = cPosition(SysEvent.motion.x, SysEvent.motion.y);
			Event.mButtonCount = SysEvent.button.clicks;
			break;

		// (0.73.0) Only game controller events are used. The raw SDL_JOY* events of the same
		// pad used to arrive too, with a different button numbering on some drivers (a
		// PlayStation pad via DirectInput sends Cross as raw button 1 = "B"), and the d-pad of
		// a pad driven by HIDAPI comes only as controller buttons, never as a hat.
		case SDL_CONTROLLERAXISMOTION:
			Event.mType = eEvent_JoyMovement;
			Event.mButton = SysEvent.caxis.axis;
			Event.mJoyAxis = SysEvent.caxis.value;
			Event.mSourceID = ControllerGet(SysEvent.caxis.which);
			break;

		case SDL_CONTROLLERBUTTONDOWN:
			Event.mType = eEvent_JoyButtonDown;
			Event.mButton = SysEvent.cbutton.button;
			Event.mSourceID = ControllerGet(SysEvent.cbutton.which);
			break;

		case SDL_CONTROLLERBUTTONUP:
			Event.mType = eEvent_JoyButtonUp;
			Event.mButton = SysEvent.cbutton.button;
			Event.mSourceID = ControllerGet(SysEvent.cbutton.which);
			break;

		case SDL_CONTROLLERDEVICEADDED:
			ControllerAdd(SysEvent.cdevice.which);
			break;

		case SDL_CONTROLLERDEVICEREMOVED:
			Event.mType = eEvent_JoyStickDisconnect;
			Event.mSourceID = ControllerGet(SysEvent.cdevice.which);
			ControllerRemove(SysEvent.cdevice.which);
			break;

		case SDL_QUIT:
#ifdef __ANDROID__
			exit( 0 );			// (0.78.3) the activity is being destroyed: end the process (see main)
#endif
			Event.mType = eEvent_Quit;
			break;
		}

		if (Event.mType != eEvent_None)
			g_Creep.EventAdd(Event);
	}

}

void cWindow::CalculateWindowSize() {
	SDL_DisplayMode current;
	SDL_GetCurrentDisplayMode(0, &current);

	while ((mOriginalResolution.mWidth * mWindow_Multiplier) <= (unsigned int) (current.w / 2) &&
		(mOriginalResolution.mHeight * mWindow_Multiplier) <= (unsigned int) (current.h / 2)) {
		++mWindow_Multiplier;
	}

	SetWindowSize(mWindow_Multiplier);
}

word cWindow::CalculateFullscreenSize() {
	SDL_DisplayMode current;
	SDL_GetCurrentDisplayMode(0, &current);
	word Multiplier = 1;

	while ((mOriginalResolution.mWidth * Multiplier) <= (unsigned int) current.w &&
			(mOriginalResolution.mHeight * Multiplier) <= (unsigned int) current.h) {
		++Multiplier;
	}

	return --Multiplier;
}

bool cWindow::CanChangeToMultiplier(const size_t pNewMultiplier) {
	SDL_DisplayMode current;
	SDL_GetCurrentDisplayMode(0, &current);

	if ((mOriginalResolution.mWidth  * pNewMultiplier >= (unsigned int) current.w ||
		mOriginalResolution.mHeight * pNewMultiplier >= (unsigned int) current.h) ||
		pNewMultiplier <= 0)
		return false;

	return true;
}

void cWindow::FrameEnd() {

	cHDTouch::get().draw(mRenderer);			// (0.78.0) touch controls over the frame
	SDL_RenderPresent(mRenderer);
	SDL_RenderClear(mRenderer);
}

void cWindow::PositionWindow() {

	SDL_SetWindowPosition(mWindow, SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED);
}

void cWindow::WindowIncrease() {
	if( fixedScreen() ) return;

	if (!mWindowMode)
		return;

	// Once we reach the max window size, go to full screen
	if (!CanChangeToMultiplier(mWindow_Multiplier + 1)) {

		SetFullScreen();
		mWindowMode = false;
		return;
	}

	if (!mWindowMode)
		return;

	SetWindowSize(mWindow_Multiplier + 1);
}

void cWindow::WindowDecrease() {
	if( fixedScreen() ) return;

	// If we're in full screen mode remove it
	if (!mWindowMode) {

		mWindowMode = true;
		SetWindowSize(mWindow_Multiplier);

		return;
	}

	if (!CanChangeToMultiplier(mWindow_Multiplier - 1))
		return;

	SetWindowSize(mWindow_Multiplier - 1);
}

void cWindow::RenderAt(cScreenSurface* pImage, cPosition pSource) {
	SDL_Rect Src;

	Src.w = mScreenSize.mWidth;
	Src.h = mScreenSize.mHeight;
	Src.x = pSource.mX;
	Src.y = pSource.mY;

	pImage->draw();

	SDL_RenderCopy(mRenderer, pImage->GetTexture(), &Src, NULL);
}

void cWindow::RenderShrunk(cScreenSurface* pImage) {
	SDL_Rect Src, Dest;
	Src.w = pImage->GetWidth();
	Src.h = pImage->GetHeight();
	Src.x = 0;
	Src.y = 0;

	// Original screen size, otherwise the logical size will adjust 
	Dest.w = mScreenSize.mWidth;
	Dest.h = mScreenSize.mHeight;

	Dest.x = 0;
	Dest.y = 0;
	
	SDL_RenderCopy(mRenderer, pImage->GetTexture(), &Src, &Dest);
}

void cWindow::SetCursor() {

	SDL_ShowCursor(0);
}

void cWindow::SetFullScreen() {
	if( fixedScreen() ) return;

	if (mWindowMode) {

		mWindow_MultiplierPrevious = mWindow_Multiplier;

		SetWindowSize(CalculateFullscreenSize());

		SDL_SetWindowFullscreen(mWindow, SDL_WINDOW_FULLSCREEN_DESKTOP);

		mWindowMode = false;
	}
	else {
		mWindowMode = true;
		SetWindowSize(mWindow_MultiplierPrevious);
	}
}

void cWindow::SetMousePosition(const cPosition& pPosition) {

	SDL_WarpMouseInWindow(mWindow, pPosition.mX, pPosition.mY);
}

void cWindow::SetScreenSize(const cDimension& pDimension) {

	mScreenSize = pDimension;
}

void cWindow::SetOriginalRes(const cDimension& pDimension) {

	mOriginalResolution = pDimension;

	if (!mWindowMode) {
		SetFullScreen();
		SetFullScreen();
	}
	else
		SetWindowSize(mWindow_Multiplier);
}

void cWindow::SetWindowTitle(const std::string& pWindowTitle) {

	SDL_SetWindowTitle(mWindow, pWindowTitle.c_str());
}

void cWindow::SetWindowSize(const int pMultiplier) {
	mWindow_Multiplier = pMultiplier;
	if( fixedScreen() ) return;

	if (mWindow) {
		if (mWindowMode)
			SDL_SetWindowFullscreen(mWindow, 0);

		SDL_SetWindowSize(mWindow, GetWindowSize().mWidth, GetWindowSize().mHeight);

		PositionWindow();
	}
}
const cDimension cWindow::GetWindowSize() const {

	return cDimension(mOriginalResolution.mWidth * mWindow_Multiplier, mOriginalResolution.mHeight * mWindow_Multiplier);
}

SDL_GameController* cWindow::ControllerAdd(int pId) {


	SDL_GameController *pad = SDL_GameControllerOpen(pId);

	SDL_JoystickID myInstance =
		SDL_JoystickInstanceID(SDL_GameControllerGetJoystick(pad));

	if (mGameControllers.find(myInstance) != mGameControllers.end())
		return pad;

	mGameControllerFree.push_back(myInstance);
	mGameControllers.insert( std::pair< SDL_JoystickID, SDL_GameController* >(myInstance, pad ));

	return pad;
}

Sint32 cWindow::ControllerGet(int pId) {
	
	std::map< SDL_JoystickID, SDL_GameController* >::iterator Iterator = mGameControllers.find(pId);
	if (Iterator == mGameControllers.end())
		return -2;		// (0.73.0) unknown pad: 0 is a valid instance id (the first pad)

	return Iterator->first;
}

void cWindow::ControllerRemove(int pId) {


	std::map< SDL_JoystickID, SDL_GameController* >::iterator Iterator = mGameControllers.find(pId);
	if (Iterator == mGameControllers.end())
		return;

	SDL_GameControllerClose(Iterator->second);
	mGameControllers.erase(Iterator);

	for (std::vector< SDL_JoystickID >::iterator JoyIT = mGameControllerFree.begin(); JoyIT != mGameControllerFree.end(); ++JoyIT) {
		
		if (*JoyIT == pId) {
			mGameControllerFree.erase(JoyIT);
			break;
		}
	}
}

SDL_JoystickID cWindow::ControllerGetFree() {

	if (mGameControllerFree.empty())
		return 0;

	SDL_JoystickID ID = mGameControllerFree.back();
	mGameControllerFree.pop_back();

	return ID;
}

void cWindow::ControllerFree(SDL_JoystickID pId) {
	mGameControllerFree.push_back(pId);
}

SDL_JoystickID cWindow::ControllerIsFree(SDL_JoystickID pId) {

	for (std::vector< SDL_JoystickID >::iterator JoyIT = mGameControllerFree.begin(); JoyIT != mGameControllerFree.end(); ++JoyIT) {

		if (*JoyIT == pId)
			return true;
	}

	return false;
}

void cWindow::ControllerRemoveFree(SDL_JoystickID pId) {

	for (std::vector< SDL_JoystickID >::iterator JoyIT = mGameControllerFree.begin(); JoyIT != mGameControllerFree.end(); ++JoyIT) {

		if (*JoyIT == pId) {
			mGameControllerFree.erase(JoyIT);
			return;
		}
	}
}
