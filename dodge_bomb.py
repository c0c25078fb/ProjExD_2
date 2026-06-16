import os
import random
import sys
import pygame as pg
import time


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5), #　上矢印キー　
    pg.K_DOWN: (0, +5), #　下矢印キー　
    pg.K_LEFT: (-5, 0), #　左矢印キー　
    pg.K_RIGHT: (+5, 0), #　右矢印キー　
    }
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    
    """
    引数：こうかとんRect or ばくだんRect
    戻り値：判定結果タプル (横方向判定結果, 縦方向判定結果)
    画面内ならTrue, 画面外ならFalse
    """
    yoko, tate =True, True
    if rct.left < 0 or WIDTH < rct.right: #横方向判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom: #縦方向判定
        tate = False
    return yoko, tate

def gameover(screen: pg.Surface) -> None: #演習１：ゲームオーバー画面の表示
    """
    引数：画面Surface
    戻り値：なし
    """
    bluck = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(bluck, (0, 0, 0), (0, 0, WIDTH, HEIGHT))
    bluck.set_alpha(200)
    fonto = pg.font.Font(None, 70)
    text = fonto.render("Game Over", True, (255, 255, 255))
    bluck.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - text.get_height()//2))
    kk_img_2 = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    bluck.blit(kk_img_2, (WIDTH//2 - text.get_width()//2 - 60, HEIGHT//2 - text.get_height() + 20//2))
    bluck.blit(kk_img_2, (WIDTH//2 - text.get_width()//2 + 275, HEIGHT//2 - text.get_height() + 20//2))
    screen.blit(bluck, (0, 0))
    pg.display.update()
    time.sleep(5) 
    
def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]: # 演習２：爆弾の画像と加速のリストを作成
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs

def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]: # 演習３：飛ぶ方向に従ってこうかとん画像を切り替える
    kk_dict = {
        (0, 0): pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9),
        (5, 0): pg.transform.flip(pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9), True, False),
        (5, 5): pg.transform.flip(pg.transform.rotozoom(pg.image.load("fig/3.png"), 45, 0.9), True, False),
        (0, 5): pg.transform.flip(pg.transform.rotozoom(pg.image.load("fig/3.png"), 90, 0.9), True, False),
        (-5, 5): pg.transform.rotozoom(pg.image.load("fig/3.png"), 45, 0.9),
        (-5, 0): pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9),
        (-5, -5): pg.transform.rotozoom(pg.image.load("fig/3.png"), -45, 0.9),
        (0, -5): pg.transform.flip(pg.transform.rotozoom(pg.image.load("fig/3.png"), -90, 0.9), True, False),
        (5, -5): pg.transform.flip(pg.transform.rotozoom(pg.image.load("fig/3.png"), -45, 0.9), True, False)
    }
    return kk_dict

def calc_orientation(org: pg.Rect, dst: pg.Rect, current_xy: tuple[float, float])-> tuple[float, float]:    # 演習４：追従型爆弾
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery
    current_norm = (dx**2 + dy**2) ** 0.5
    target_norm = 50 ** 0.5
    x_new = (dx / current_norm) * target_norm
    y_new = (dy / current_norm) * target_norm
    v_new = [-x_new, -y_new]
    if current_norm < 300:
        return current_xy
    return v_new
         
def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg") 
    #こうかとんの初期化   
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    
    bb_imgs, bb_accs = init_bb_imgs()   # 演習２：爆弾の画像と加速のリストを作成


    
    #爆弾の初期化
    bb_img = pg.Surface((20, 20)) #爆弾用の空のSurface
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10) #半径10の赤の円を描画
    bb_img.set_colorkey((0, 0, 0))
    bb_rct = bb_img.get_rect() #爆弾Rect
    bb_rct.centerx = random.randint(0, WIDTH) #横初期座標
    bb_rct.centery = random.randint(0, HEIGHT) #縦初期座標
    vx, vy = +5, +5
    
    kk_dict = get_kk_imgs() # 演習３：飛ぶ方向に従ってこうかとん画像を切り替える
    
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        if kk_rct.colliderect(bb_rct): #こうかとんRectとばくだんRectが重なったら
            gameover(screen) #演習１：ゲームオーバー画面の表示
            return
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        #if key_lst[pg.K_UP]:
            #sum_mv[1] -= 5
        #if key_lst[pg.K_DOWN]:
            #sum_mv[1] += 5
        #if key_lst[pg.K_LEFT]:
            #sum_mv[0] -= 5
        #if key_lst[pg.K_RIGHT]:
            #sum_mv[0] += 5
        
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0] #横方向の移動量
                sum_mv[1] += mv[1] #縦方向の移動量
                
        kk_img = kk_dict[tuple(sum_mv)]
        
                
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1]) #動きをなかったことにする
        screen.blit(kk_img, kk_rct)
        
        
        bb_rct.move_ip(vx, vy)
        
        vx, vy = calc_orientation(kk_rct, bb_rct, (vx, vy))  # 演習４：追従型爆弾
        avx = vx*bb_accs[tmr//250]  # 演習２：爆弾の加速
        avy = vy*bb_accs[tmr//250]
        bb_img = bb_imgs[min(tmr//100, 9)]
        bb_rct.move_ip(avx, avy) 
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        bb_img.set_colorkey((0, 0, 0))


        
        yoko, tate = check_bound(bb_rct)
        if not yoko: #横方向にはみ出ていたら
            vx *= -1
        if not tate: #縦方向にはみ出ていたら
            vy *= -1
        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
