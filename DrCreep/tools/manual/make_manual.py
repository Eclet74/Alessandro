"""
Game manual of the HD Edition (manual.pdf, shipped in the Windows zip).

An A5 booklet like the original 1984 instructions, rewritten for this version: the PC keys
and gamepad buttons for every action, the options menu, saving on the castle map, the HD
look of the castle furnishings. Cover: img/cover.jpg (user's picture, 16/12/2026).

    python3 tools/manual/make_manual.py [out.pdf]      (default: manual.pdf in DrCreep/)

Fonts from tools/hd-pack/font (Google Fonts, SIL OFL), as in the game.
"""
import os
import re
import sys

from reportlab.lib.pagesizes import A5
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, Image, NextPageTemplate, PageBreak, KeepTogether,
                                CondPageBreak)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FONT = os.path.join(ROOT, 'tools', 'hd-pack', 'font')
IMG = os.path.join(HERE, 'img')


def version():
    txt = open(os.path.join(ROOT, 'src', 'version.h')).read()
    m = re.search(r'DRCREEP_HD_VERSION\s+"([^"]+)"', txt)
    return m.group(1) if m else ''


pdfmetrics.registerFont(TTFont('Head', os.path.join(FONT, 'Cinzel-Bold.ttf')))
pdfmetrics.registerFont(TTFont('Body', os.path.join(FONT, 'IMFeENrm28P.ttf')))
pdfmetrics.registerFont(TTFont('Sans', os.path.join(FONT, 'JosefinSans-SemiBold.ttf')))
pdfmetrics.registerFont(TTFont('Keys', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))   # has the arrows
pdfmetrics.registerFont(TTFont('Creep', os.path.join(FONT, 'Creepster-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Gothic', os.path.join(FONT, 'UnifrakturMaguntia-Book.ttf')))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='Sans', italic='Body', boldItalic='Sans')

PAPER = colors.HexColor('#EFE6D2')
INK = colors.HexColor('#2A2118')
BAR = colors.HexColor('#2B2433')
GOLD = colors.HexColor('#E8C677')
GREEN = colors.HexColor('#4E7A2E')
RULE = colors.HexColor('#B9A882')
KEYBG = colors.HexColor('#3A3442')
SHADE = colors.HexColor('#E3D7BC')

W, H = A5
MARGIN = 14 * mm

body = ParagraphStyle('body', fontName='Body', fontSize=10.2, leading=13.2, textColor=INK,
                      alignment=TA_JUSTIFY, spaceAfter=5)
lead = ParagraphStyle('lead', parent=body, fontSize=10.8, leading=14)
sub = ParagraphStyle('sub', fontName='Head', fontSize=10.5, leading=13, textColor=INK,
                     alignment=TA_CENTER, spaceBefore=6, spaceAfter=4)
cell = ParagraphStyle('cell', fontName='Body', fontSize=8.9, leading=11, textColor=INK, alignment=TA_LEFT)
cellh = ParagraphStyle('cellh', fontName='Head', fontSize=8.2, leading=10, textColor=GOLD, alignment=TA_LEFT)
note = ParagraphStyle('note', parent=body, fontSize=9, leading=11.5, textColor=colors.HexColor('#5A4A36'))
caption = ParagraphStyle('cap', parent=note, alignment=TA_CENTER, fontSize=8.4, leading=10.5, spaceBefore=2)
small = ParagraphStyle('small', parent=body, fontSize=8.6, leading=11, alignment=TA_LEFT)


def key(k):
    """A key cap inside running text."""
    return (f'<font face="Keys" size="7" color="#F2EBDD" backColor="#3A3442">&nbsp;{k}&nbsp;</font>')


def term(t):
    return f'<font face="Head" size="9.6">{t}.</font>'


class Banner(Table):
    """Dark heading bar with gold capitals, as in the original booklet."""
    def __init__(self, text):
        p = Paragraph(text.upper(), ParagraphStyle('ban', fontName='Head', fontSize=10.5, leading=13,
                                                   textColor=GOLD, alignment=TA_CENTER))
        super().__init__([[p]], colWidths=[W - 2 * MARGIN - 16 * mm])
        self.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), BAR),
                                  ('TOPPADDING', (0, 0), (-1, -1), 4), ('BOTTOMPADDING', (0, 0), (-1, -1), 4)]))
        self.hAlign = 'CENTER'
        self.spaceBefore = 6
        self.spaceAfter = 7


def banner(text):
    return [CondPageBreak(40 * mm), Banner(text)]


def table(rows, widths, head=True):
    data = []
    for i, r in enumerate(rows):
        st = cellh if (head and i == 0) else cell
        data.append([Paragraph(c, st) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    style = [('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
             ('LINEBELOW', (0, 0), (-1, -1), 0.4, RULE),
             ('TOPPADDING', (0, 0), (-1, -1), 2.6), ('BOTTOMPADDING', (0, 0), (-1, -1), 2.6),
             ('LEFTPADDING', (0, 0), (-1, -1), 3), ('RIGHTPADDING', (0, 0), (-1, -1), 3)]
    if head:
        style += [('BACKGROUND', (0, 0), (-1, 0), BAR)]
    for i in range(1 if head else 0, len(rows)):
        if i % 2 == 0:
            style.append(('BACKGROUND', (0, i), (-1, i), SHADE))
    t.setStyle(TableStyle(style))
    t.spaceBefore, t.spaceAfter = 3, 7
    return t


def picture(name, width, text=None):
    from PIL import Image as PI
    p = os.path.join(IMG, name)
    w, h = PI.open(p).size
    out = [Image(p, width=width, height=width * h / w)]
    if text:
        out.append(Paragraph(text, caption))
    return KeepTogether(out + [Spacer(1, 5)])


# --- page decoration ------------------------------------------------------------------------
def cover_page(c, doc):
    from PIL import Image as PI
    c.saveState()
    c.setFillColor(colors.black)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    p = os.path.join(IMG, 'cover.jpg')
    iw, ih = PI.open(p).size
    k = max(W / iw, H / ih)                  # fill the page, crop the overflow evenly
    dw, dh = iw * k, ih * k
    c.drawImage(p, (W - dw) / 2, (H - dh) / 2, dw, dh)
    # a dark band at the foot for the edition line
    c.setFillColor(colors.Color(0, 0, 0, alpha=0.55))
    c.rect(0, 0, W, 11 * mm, stroke=0, fill=1)
    c.setFillColor(colors.HexColor('#D9D2A8'))
    c.setFont('Head', 8.5)
    c.drawCentredString(W / 2, 4.3 * mm, f'INSTRUCTIONS  •  HD EDITION {version()}  •  FOR WINDOWS')
    c.restoreState()


def paper_page(c, doc):
    c.saveState()
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setStrokeColor(RULE)
    c.setLineWidth(0.5)
    c.line(MARGIN, H - 10 * mm, W - MARGIN, H - 10 * mm)
    c.line(MARGIN, 10 * mm, W - MARGIN, 10 * mm)
    c.setFillColor(colors.HexColor('#7A6A50'))
    c.setFont('Head', 6.8)
    c.drawString(MARGIN, H - 8.6 * mm, 'THE CASTLES OF DOCTOR CREEP')
    c.drawRightString(W - MARGIN, H - 8.6 * mm, f'HD EDITION {version()}')
    c.setFont('Body', 8.5)
    c.drawCentredString(W / 2, 6.2 * mm, str(doc.page - 1))
    c.restoreState()


# --- text -------------------------------------------------------------------------------------
def story():
    P = lambda t, s=body: Paragraph(t, s)
    tw = W - 2 * MARGIN
    s = [NextPageTemplate('paper'), PageBreak()]

    # title block
    s += [Spacer(1, 4 * mm),
          P('The Castles of', ParagraphStyle('t1', fontName='Gothic', fontSize=17, leading=20,
                                             textColor=colors.HexColor('#8A6A2A'), alignment=TA_CENTER)),
          P('Doctor Creep', ParagraphStyle('t2', fontName='Creep', fontSize=30, leading=34,
                                           textColor=GREEN, alignment=TA_CENTER)),
          P(f'Game instructions — HD Edition {version()} for Windows',
            ParagraphStyle('t3', parent=sub, fontSize=9, spaceBefore=2)),
          Spacer(1, 3 * mm)]

    s += banner('Getting started')
    s += [P('Unzip the whole archive into a folder of your choice, open the <b>DrCreep-Windows</b> '
            'folder and double-click <b>DrCreep.exe</b>. Nothing needs to be installed. The disk image of '
            'the original game (<i>drcreep.d64</i>) is already in the <b>data</b> folder: the castles are '
            'read from it, so keep it there.'),
          P('If Windows shows a blue “Windows protected your PC” warning (the program is not '
            'signed), click <i>More info</i> and then <i>Run anyway</i>. This is needed only the first time.', note),
          P('When the game starts, a painting of the castle appears with its opening music (any key '
            'skips it), then the screen of the controls, and then the title screen, where a small '
            'scene shows an explorer fleeing from the castle’s monsters. A strip of function keys '
            'at the foot of every screen reminds you what you can do there.'),
          P(f'{key("F10")} switches between a window and full screen; in a window, {key("&minus;")} and '
            f'{key("+")} make the window smaller or larger.')]

    s += banner('The game')
    s += [P('You are about to begin a tour of some of the strangest real estate ever placed on the '
            'market: the Castles of Dr. Creep. Your goal is to complete your tour alive. Your visit to '
            'each of the 13 castles is timed, so don’t dawdle.'),
          P('You can enter the castles alone, but you may find it more comforting to have a friend '
            'along. With two players this becomes a game where cooperation, not competition, is what '
            'counts.'),
          P('Before you embark on the tour, spend a few moments with the <b>Tutorial</b>: a short '
            'castle whose rooms explain, one at a time, everything you need to get started. Press '
            f'{key("F4")} on the title screen to play it. You don’t need to read this whole manual: '
            'set it aside once you have entered your first castle and come back to it when needed.'),
          picture('title.jpg', tw * 0.92, 'The title screen: the castle you will enter (F1 to choose another one). Press Action to begin.')]

    # --- controls ---
    s += banner('Controls')
    s += [P('The game is played with the keyboard or with one or two gamepads (Xbox or PlayStation '
            'controllers), even mixed: one player on the keyboard and one on a gamepad. The first '
            'gamepad that is used belongs to player 1, the second to player 2. Wherever this manual '
            'says <b>Action</b>, press the key or button of the player concerned in the table below.'),
          P('Player 1 plays with W A S D and player 2 with the arrow keys, so that two players can share '
            'one keyboard. When player 1 plays alone, the arrows, Right Ctrl and Right Shift work for '
            'player 1 too.'),
          P('Moving and acting', sub)]
    cw = [tw * 0.31, tw * 0.25, tw * 0.20, tw * 0.24]
    s += [table([
        ['Action', 'Player 1', 'Player 2', 'Gamepad'],
        ['Walk left / right', f'{key("A")} {key("D")}', f'{key("&larr;")} {key("&rarr;")} or keypad {key("4")} {key("6")}', 'left stick or d-pad'],
        ['Climb a ladder up / down; slide down a pole', f'{key("W")} {key("S")}', f'{key("&uarr;")} {key("&darr;")} or keypad {key("8")} {key("2")}', 'stick or d-pad up / down'],
        ['<b>Action</b>: doorbells, keys, locks, buttons, ray gun fire, teleport, start, continue',
         f'{key("Space")} or {key("Left Ctrl")}', f'{key("Right Ctrl")} or keypad {key("0")}', 'Cross (A)'],
        ['Go through an open door', f'{key("E")} or {key("W")}+{key("D")}',
         f'{key("Right Shift")}, keypad {key("9")} or {key("&uarr;")}+{key("&rarr;")}', 'Circle (B), or stick up and to the right'],
    ], cw)]
    s += [P('Function keys', sub)]
    cw2 = [tw * 0.22, tw * 0.78]
    s += [table([
        ['Where', 'Keys'],
        ['Title screens',
         f'{key("F1")} choose the castle &nbsp;{key("F2")} options &nbsp;{key("F3")} best times &nbsp;'
         f'{key("F4")} play the Tutorial &nbsp;{key("F5")} credits &nbsp;{key("Esc")} quit the program'],
        ['Crossroads',
         f'{key("&uarr;")}{key("&darr;")} choose the castle &nbsp;Action go &nbsp;{key("Esc")} back'],
        ['Options menu',
         f'{key("&uarr;")}{key("&darr;")} choose &nbsp;Action select &nbsp;{key("F2")} controls screens &nbsp;'
         f'{key("Esc")} close &nbsp;{key("F4")} Tutorial &nbsp;{key("F5")} credits'],
        ['Castle map', f'Action continue &nbsp;{key("F1")} save the game &nbsp;{key("F2")} load a game &nbsp;'
                       f'{key("Esc")} end the game and return to the title'],
        ['In a room', f'{key("F1")} pause / resume &nbsp;{key("Esc")} give up: every player in the room loses a life'],
        ['Everywhere', f'{key("F6")} sound: all on <font face="Keys" size="7">&rarr;</font> music off <font face="Keys" size="7">&rarr;</font> all off &nbsp;{key("F10")} full screen &nbsp;'
                       f'{key("&minus;")} {key("+")} window size'],
        ['Typing a name', f'letters, digits and spaces, {key("Backspace")} to correct, {key("Return")} to confirm, {key("Esc")} to cancel'],
    ], cw2)]
    s += [P('Gamepad buttons', sub),
          table([
              ['Button (Xbox / PlayStation)', 'Same as'],
              [f'{key("A")} / Cross', 'Action; also confirms a saved game name'],
              [f'{key("B")} / Circle', 'go through an open door; leaves the list of saved games'],
              [f'{key("X")} / Square', f'{key("F2")}: load a game on the castle map, options on the title'],
              [f'{key("Y")} / Triangle', f'{key("Return")}: confirm a name'],
              [f'{key("Start")} / Options', f'{key("F1")}: the crossroads on the title, pause, save on the castle map'],
              [f'{key("Back")} / Share', f'{key("Esc")}: close a menu, give up in a room, end the game from the map'],
              [f'{key("LB")} {key("RB")} / L1 R1', f'{key("&minus;")} {key("+")}: window size'],
          ], [tw * 0.28, tw * 0.72]),
          P(f'{key("F3")}, {key("F4")}, {key("F5")}, {key("F6")} and {key("F10")} '
            'are on the keyboard only.', note)]
    s += [picture('keyboard.jpg', tw * 0.8, 'The controls screen (F2 in the options menu).')]

    # --- starting ---
    s += banner('Starting a game')
    s += [P(f'{term("One player")} On the title screen player 1 presses Action '
            f'({key("Space")} or {key("Right Ctrl")}, or Cross on the first gamepad).'),
          P(f'{term("Two players")} On the title screen player 2 presses {key("2")}, {key("0")} on the '
            'numeric keypad or Cross on the second gamepad: both players enter the castle.'),
          P(f'{term("Choosing the castle")} The title screen shows the castle you are about to enter. To '
            f'pick another, press {key("F1")} (Start / Options on a gamepad): you stand at a crossroads, in '
            'front of a crooked signpost with a board for every castle and a blood red one for the Tutorial. '
            f'Use {key("&uarr;")} {key("&darr;")} to light up a board (its castle is written in the dark of the '
            f'forest) and press Action: the castle is loaded. {key("Esc")} returns to the title without changing castle.'),
          picture('crossroads.jpg', tw * 0.9, 'The crossroads (F1 on the title screen).'),
          P(f'{term("Options")} Press {key("F2")} on the title screen (Square on a gamepad). The right '
            f'column sums up the controls; {key("F2")} again shows the controls screens.'),
          P(f'<i>Load saved game</i> resumes a saved game, <i>Best times</i> shows the '
            'records, <i>Unlimited lives</i> switches unlimited lives on or off (with it on, times are not '
            'recorded), <i>Close menu</i> returns to the title screen.'),
          P(f'{term("Settings")} Below the options, Action switches each setting on or off; they are kept '
            'for the next time. <i>GPU rendering</i> lets the graphics card draw the room backdrops (on by '
            'default; shown as N/A, and left off, when the computer has no graphics card the game can use). '
            '<i>Safe room entry</i> gives a moment of safety, shown by a pale glow, as you step into a room. '
            '<i>Easy mode</i> makes monsters and ray gun beams slower and gives two more lives (times are not '
            'recorded). <i>Map key hints</i> marks with a golden key the rooms on the map where you saw a key '
            'and left it there.'),
          picture('options.jpg', tw * 0.9, 'The options menu (F2 on the title screen).')]

    s += banner('Players and lives')
    s += [P('You have three lives as you enter a castle. If you lose a life, you return to your '
            'original starting point, but everything in the castle remains just as you left it and you '
            'keep any keys you have collected. If you are playing with a partner, your partner stays '
            'where they were when you lost your life: you will have to catch up to venture forth together.')]

    s += banner('Viewing the map')
    s += [P('Every time you go through a door, a map of the castle is displayed. It shows the rooms '
            'explored so far and the room you are about to enter; gaps in the walls are the doorways '
            'between the rooms. The captions at the top show which players are “up” this '
            'turn, with the time of their tour; their colour tells how many lives remain: '
            '<b>green</b> three, <b>yellow</b> two, <b>red</b> one.'),
          P('Each player’s position is marked by a flashing arrow in that player’s colour. '
            'To go on into the room, press Action (in a two-player game, both players press their '
            f'own). The map is also where you save ({key("F1")}) and load ({key("F2")}) a game.'),
          picture('map.jpg', tw * 0.78, 'The castle map, with the keys of the map at the foot.')]

    # --- rooms ---
    s += banner('Rooms')
    s += [P('The rooms in each of the 13 castles are unique, yet many of their furnishings are the '
            'same. The following clues may help you as you make your way through the castles.'),
          P(f'{term("Colour-coded rooms")} Every room has a colour, the one shown on the map, and its '
            'walkways are of that colour. Each colour is also a different part of the castle, with '
            'its own furnishings and sounds: the green alchemy laboratories with their bubbling flasks, '
            'the boiler rooms, the clockwork rooms with their turning gears, the dungeons, the flooded '
            'crypts dripping with water, the libraries, the mausoleums and more. Through an open doorway '
            'you can glimpse the colour of the room beyond.'),
          P(f'{term("Doors")} Doorways between rooms are stone arches with green lanterns at their '
            'sides; a closed one is barred by an iron gate. To leave through an open doorway, stand in '
            f'front of it and press the door key ({key("E")} for player 1, {key("Right Shift")} or {key("9")} on the keypad for player 2, Circle on a gamepad) or push '
            'up and to the right together: Up alone is not enough.'),
          P(f'{term("Doorbells")} Next to some doors there is a doorbell: a yellow warning plate with a '
            'round button of the same colour as its door. Stand directly in front of it and press '
            'Action: the door opens.'),
          P(f'{term("Locks and keys")} Some doors have a lock instead: a keyhole on a coloured stud. You '
            'operate it as a doorbell, but you must carry the key of the same colour. Keys lie '
            'throughout the castle: stand in front of one and press Action to pick it up. Only the '
            'player who picked up a key can use it; players cannot give keys to each other.'),
          P('Doors that have neither a doorbell nor a lock must be opened from the other side.', note),
          P(f'{term("Ladders and sliding poles")} Use them to get from one walkway to another. You can '
            'climb up and down the copper ladders, but you can only slide down the steel poles.'),
          picture('room.jpg', tw * 0.92, 'A laboratory room: lightning machines, force field, '
                  'ladders, poles and a key.')]

    s += banner('Obstacles')
    s += [P('Scattered throughout the castles are fiendish obstacles, any of which could spell a quick '
            'end to the unwary explorer. If you are clever, you can turn them to your advantage.'),
          P(f'{term("Lightning machines")} Glass tubes with a glowing sphere at the bottom. When a machine '
            'is on, bolts that can easily take the life of a player leap from the sphere to the walkway '
            'below. Each machine is controlled by a knife switch on the wall: stand in front of it and '
            f'push Up or Down ({key("&uarr;")} {key("&darr;")}) to switch it on or off.'),
          P(f'{term("Force fields")} Crackling green beams between red emitters that block some '
            'walkways. They will not hurt you, but beware of being shut in a dead end. The octagonal '
            'brass timer next to them, with its ring of lamps and its hand, switches the field off: stand '
            'in front of it and press Action. The hand goes round in about eight seconds, and when it '
            'gets back the field returns.'),
          P(f'{term("Mummies")} The first time you pass in front of a golden ankh set in the wall, a '
            'mummy rises from its stone tomb. Mummies are slower than you and cannot use ladders or '
            'poles, but if one catches you, you lose a life. Get rid of a mummy with a lightning '
            'machine, with the ray gun, or by opening a trapdoor beneath its feet.'),
          P(f'{term("Ray guns")} Ray guns move slowly up and down toothed racks; left alone, they line '
            'themselves up with you and shoot. Their controller is a lever on the wall: stand in front '
            f'of it, push Up or Down to move the gun along its rack and press Action to fire.'),
          P(f'{term("Matter transmitters")} The booths straddling the walkways are transmitters; the '
            'receivers are the round coloured plates on the walls. Step into a booth and hold Up: '
            'the light inside the booth cycles through the colours of the receivers. Press Action and '
            'you are transported to the receiver of the colour shown.'),
          P(f'{term("Trapdoors")} Steel hatches in the walkways, with a yellow and black band. They are '
            'worked by proximity controls: iron plates with a glass “electric eye” between a red '
            'and a green lamp. Whenever a player, a mummy or a Frankenstein passes in front of one, its '
            'trapdoor opens or closes. Anyone standing over a trapdoor when it opens falls to their '
            'death; anyone approaching an open trapdoor is blocked.'),
          P(f'{term("Moving sidewalks")} Belts with yellow and black stripes. Their controller has a brass '
            'lever: stand in front of it and press Action to switch the sidewalk on or off. A '
            'sidewalk lets you move a little faster when seconds count.'),
          P(f'{term("Frankensteins")} At first they stand in their wooden coffins at the end of the '
            'walkways. When you pass directly in front of one, it leaves its coffin and pursues you. '
            'Frankensteins are more agile than mummies: they can use ladders and poles. They are '
            'destroyed the same way as mummies.')]

    s += banner('When it gets to be too much')
    s += [P(f'{term("Pause")} In a room, {key("F1")} (Start / Options on a gamepad) pauses the game, to study '
            'the room in peace; press it again to go on. The time of the pause is not counted.'),
          P(f'{term("If you are trapped")} Sometimes a player gets stuck with no way to die or escape. '
            f'Press {key("Esc")} (Back / Share) in the room: every player in the room loses a life and '
            'starts again.'),
          P(f'{term("If you want out")} Press {key("Esc")} on the castle map to end the game: the castle is '
            'reset to its original state and you return to the title screen. On the title screen '
            f'{key("Esc")} closes the program.')]

    s += banner('Saving and loading a game')
    s += [P('During long tours, or before a particularly difficult room, you may want to save your '
            'position. You can save whenever the castle map is on the screen, that is every time you '
            f'go through a door; the top right corner of the map reminds you of the keys. Press {key("F1")} '
            '(Start / Options on a gamepad): a name made of the castle, 1P or 2P and the date and time '
            f'is proposed. Change it if you like and press {key("Return")} (Cross on a gamepad); '
            f'{key("Esc")} gives up. A message confirms <i>Game saved</i>.'),
          P(f'To resume a saved game, press {key("F2")} on the castle map (Square on a gamepad), or choose '
            '<i>Load saved game</i> in the options menu (F2 on the title). The saved games are listed, newest first, with '
            f'their castle, players and date: choose one with {key("&uarr;")} {key("&darr;")} and press '
            'Action or Return. The game switches to the castle of the saved game and you find yourself '
            'back where you saved.'),
          P('Saved games are kept in the <b>data\\save\\games</b> folder, one file each; to delete one, '
            'delete its file. Games saved with earlier versions (on the Commodore 64 disk images in '
            '<b>data\\save</b>) are at the end of the list, marked <i>old save</i>: load them with their '
            'castle chosen at the crossroads (F1 on the title).', note)]

    s += banner('Completing your tour')
    s += [P('When you have made it through a castle’s rooms, you can escape through the one door '
            'that leads outside: the great castle gate, a massive wooden double door. Go through it to '
            'end your tour in triumph. The escape screen also shows how many of the castle’s rooms you '
            'explored, your average and longest time in a room, and the lives you lost.')]

    s += banner('Best times')
    s += [P('Your time is entered automatically in the table of the ten best times of the castle if:'),
          P('1) you did not use <i>Unlimited lives</i> or <i>Easy mode</i>;<br/>2) you did not save and resume the game;<br/>'
            '3) your time is among the ten fastest for that castle.', ParagraphStyle('ind', parent=body, leftIndent=8 * mm)),
          P(f'Type your initials when asked and press {key("Return")}. The best times can be viewed at any '
            f'time with {key("F3")} on the title screen or with <i>Best times</i> in the options menu; '
            'they are kept between sessions in the data\\save\\scores folder, one file per castle.')]

    s += banner('Sound')
    s += [P('The HD Edition has a soundtrack and new sound effects: music on the title screen and '
            'during play, creaking gates, crackling machines, the cries of the monsters, and in many '
            f'rooms the quiet sounds of the place. {key("F6")} switches the music off, then all sound, '
            'then everything back on; a message shows the choice.'),
          P('To play with the original Commodore 64 sound, rename or delete the <b>data\\audio</b> '
            'folder. In the same way, renaming <b>data\\hd</b> brings back the original graphics.', note)]

    # --- credits ---
    s += banner('Credits')
    s += [P('<b>The Castles of Dr. Creep</b> was written by <b>Ed Hobbs</b> and published in 1984 for the '
            'Commodore 64.', small),
          P('This PC version is an open source reimplementation of the original program by '
            '<b>Robert Crossfield</b> (GPL v3 licence, see License.txt), extended with the HD Edition: '
            'new graphics, animations, menus, sound and music.', small),
          P('<b>Music</b>: “Graveyard Shift”, “Halls of the Undead”, “Phantom '
            'from Space”, “Supernatural Radio A” by Kevin MacLeod (incompetech.com), '
            'licensed under Creative Commons: By Attribution 4.0 License.', small),
          P('<b>Sound effects</b>: Zane Little Music, Kenney, artisticdude, psychhead_, rubberduck '
            '(OpenGameArt.org, CC0) and SoundDino.com. Full list in data\\audio\\crediti.txt and on the '
            f'credits screen ({key("F5")}).', small),
          P('<b>Fonts</b>: Cinzel, Josefin Sans, IM Fell English, Creepster, UnifrakturMaguntia '
            '(Google Fonts, SIL Open Font License); DejaVu Sans for the key caps.', small)]
    return s


def build(out):
    doc = BaseDocTemplate(out, pagesize=A5, leftMargin=MARGIN, rightMargin=MARGIN,
                          topMargin=14 * mm, bottomMargin=14 * mm,
                          title='The Castles of Doctor Creep - Instructions (HD Edition)',
                          author='The Castles of Dr. Creep HD Edition')
    full = Frame(0, 0, W, H, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id='full')
    text = Frame(MARGIN, 13 * mm, W - 2 * MARGIN, H - 27 * mm, leftPadding=0, rightPadding=0,
                 topPadding=0, bottomPadding=0, id='text')
    doc.addPageTemplates([PageTemplate('cover', [full], onPage=cover_page),
                          PageTemplate('paper', [text], onPage=paper_page)])
    doc.build([Spacer(1, 1)] + story())


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'manual.pdf'))
