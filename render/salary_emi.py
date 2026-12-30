"""Render Reel 06 with small, timed gestures on the open-mic stage."""
from open_mic import ROOT, face, emotions, render
from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
import numpy as np
import math

folder = Path(ROOT)/'reels/06-standup-salary-emi'
expressions = [(0,'story'),(1.68,'doubt'),(3.36,'wry'),(4.46,'flat'),
               (6.14,'stern'),(7.71,'shock'),(9.15,'wry'),(10.59,'stern'),
               (12.53,'firm'),(13.53,'wry'),(14.31,'stern'),(15.73,'flat'),
               (16.5,'sheepish'),(18.63,'aside'),(19.84,'flat'),(21.19,'sheepish')]
times = [t for t,_ in expressions]
values = np.array([emotions[e] for _,e in expressions])
blinks = [1.43,5.74,7.43,10.27,13.99,15.52,19.66,21.48]

# Stage coordinates relative to (300,350). Separate pivots for hips, elbow and wrist.
outline = [(107,362),(98,360),(105,340),(100,332),(99,310),(109,292),
 (116,280),(141,274),(139,249),(121,228),(111,203),(107,176),(90,195),
 (86,164),(99,135),(67,169),(72,140),(93,105),(60,124),(84,93),
 (126,66),(151,59),(108,58),(145,45),(188,43),(215,53),(188,36),
 (166,27),(205,25),(236,36),(259,57),(240,30),(264,48),(279,73),
 (311,86),(282,85),(306,105),(324,138),(306,124),(314,164),
 (304,147),(308,185),(294,225),(268,255),(282,262),(284,274),(297,285),
 (296,302),(320,347),(338,352),(341,361),(352,360),(370,385),
 (368,402),(350,411),(329,418),(307,402),(303,395),(309,435),(321,458),
 (316,474),(307,483),(309,499),(298,506),(204,513),(189,507),(188,491),
 (172,474),(182,436),(180,382),(169,409),(158,417),(148,431),
 (127,435),(106,417),(107,396),(116,377),(115,358)]
arm = [(348,376),(396,309),(402,292),(412,284),(431,277),(445,265),
       (455,267),(458,278),(447,288),(436,291),(466,299),(491,295),
       (503,301),(500,313),(469,327),(448,330),(409,325),(356,387)]
wrist = (405,314)
elbow = (352,379)
hip = (242,495)

def mask(size, points):
    m = Image.new('L',size)
    ImageDraw.Draw(m).polygon(points,fill=255)
    return m.filter(ImageFilter.GaussianBlur(.85))

def turn(point, pivot, angle):
    c,s = math.cos(math.radians(angle)),math.sin(math.radians(angle))
    x,y = point[0]-pivot[0], point[1]-pivot[1]
    return pivot[0]+x*c+y*s, pivot[1]-x*s+y*c

def pulse(t, center, width):
    return math.exp(-((t-center)/width)**2)

def rotate(layer, angle, pivot):
    return layer.rotate(angle, Image.Resampling.BICUBIC, center=pivot)

class Comic:
    face_cues = (times, values, blinks)
    samples = [.9,4.6,8.3,11.7,13.38,14.56,17.45,21.38]

    def __init__(self, stage, tile):
        self.tile = tile
        self.box = (300,350,850,950)
        self.source = stage.crop(self.box)
        self.body = mask(self.source.size,outline)
        self.palm = self.source.copy()
        self.palm.putalpha(mask(self.source.size,arm[1:-1]))
        # Fill the narrow exposed margins with adjacent curtain texture.
        cover = Image.new('L',self.source.size)
        d = ImageDraw.Draw(cover)
        for polygon in (outline,arm):
            d.polygon(polygon,fill=255)
            d.line(polygon+[polygon[0]],fill=255,width=7,joint='curve')
        d.line([(104,358),(94,387),(88,435),(80,512),(74,565)],255,10)
        d.ellipse((65,21,320,252),fill=255)
        d.rectangle((120,40,265,105),fill=255)
        d.ellipse((102,363,174,440),fill=255)
        d.rectangle((181,473,305,517),fill=255)
        cloth = np.array(self.source)
        for a,b,dx in [(62,101,48),(154,225,160),(270,310,46)]:
            cloth[491:,a:b] = cloth[491:,a+dx:b+dx]
        cloth[:491] = cloth[530+np.arange(491)%62]
        self.back = self.source.copy()
        self.back.paste(Image.fromarray(cloth),mask=cover.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2)))
        # Extend the shins behind the hoodie so their tops stay hidden through a lean.
        d = ImageDraw.Draw(self.back)
        d.line([(215,481),(205,529)],'#09050a',16)
        d.line([(286,481),(290,529)],'#09050a',15)

    def gesture(self,t):
        def beat(center,width):
            return pulse(t,center,width)
        lean = (.32*math.sin(1.93*t)+1.6*beat(2.5,1.1)-1.3*beat(4.6,.58)
                +1.35*beat(6.55,.7)-1.95*beat(8.5,1.05)+1.45*beat(11.75,.7)
                -.92*beat(13.25,.6)+1.9*beat(14.72,.44)-1.5*beat(17.75,1.22))
        shrug = (beat(4.42,.48)+.9*beat(8.36,.65)+beat(11.67,.47)
                 +1.16*beat(13.22,.5)+.7*beat(20.17,.52))
        elbow_angle = 8*shrug - 5*beat(15.51,.8)-4*beat(18.9,1)
        wrist_angle = 4*shrug-6*beat(14.68,.4)
        drop = round(1.5*math.sin(t*1.87)-4*shrug+4*beat(15.35,.55)+3*beat(19.6,.8))
        return lean, elbow_angle, wrist_angle, drop

    def draw(self,img,t,level,low):
        lean, elbow_angle, wrist_angle, drop = self.gesture(t)
        body = self.source.copy()
        body.paste(face(self.tile,t,level,low,*self.face_cues),(50,15))
        body.putalpha(self.body)
        hand = rotate(self.palm,wrist_angle,wrist)
        joint = turn(wrist,elbow,elbow_angle)
        hand = rotate(hand,elbow_angle,elbow)
        limbs = Image.new('RGBA',body.size)
        d = ImageDraw.Draw(limbs)
        d.line([elbow,joint],fill='#0d0709',width=16)
        d.line([elbow,joint],fill='#ffe1be',width=8)
        limbs.alpha_composite(hand)
        limbs.alpha_composite(body)
        actor = rotate(limbs,lean,hip)
        back = self.back.copy()
        # The cable follows the mic at the top and remains anchored near the floor.
        x,y = turn((106,355),hip,lean)
        cable = [(x*(1-u)**2+2*(x-22)*u*(1-u)+77*u*u,
                  (y+drop)*(1-u)**2+2*421*u*(1-u)+584*u*u) for u in np.linspace(0,1,50)]
        d = ImageDraw.Draw(back)
        d.line(cable,fill='#10070a',width=6)
        d.line(cable,fill='#5e3229',width=2)
        back.paste(actor,(0,drop),actor)
        img.paste(back,self.box)

if __name__ == '__main__':
    render(folder=folder,performer=Comic)
