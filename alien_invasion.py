import sys
import pygame
from time import sleep
from settings import Settings
from ship import Ship
from bullet import Bullet
from alien import Alien
from game_stats import GameStats
from button import Button
from scoreboard import Scoreboard


class AlienInvasion:
    def __init__(self):
        pygame.init()
        self.settings=Settings()
        self.screen=pygame.display.set_mode((self.settings.screen_width,self.settings.screen_height))
        ##self.screen=pygame.display.set_mode((0,0),pygame.FULLSCREEN)
        ##self.settings.screen_width=self.screen.get_rect().width
        ##self.settings.screen_height=self.screen.get_rect().height
        pygame.display.set_caption("Alien Invasion")
        self.ship=Ship(self)
        self.bullets=pygame.sprite.Group()
        self.aliens=pygame.sprite.Group()
        self.create_fleet()
        self.stats=GameStats(self)
        self.play_button=Button(self,"Play")
        self.sb=Scoreboard(self)
        #初始化各个个体

    def run_game(self):
        while True:
            self.check_events()#检测键盘操作
            if self.stats.game_active:    
                self.ship.update()#更新飞船位置
                self.update_bullets()#更新子弹位置数量
                self.update_aliens()#更新外星人位置
            self.update_screen()#重新显示屏幕
            
        #运行游戏

    def check_events(self):
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                sys.exit()
            elif event.type==pygame.KEYDOWN:
                self.check_keydown_event(event)    
            elif event.type==pygame.KEYUP:
                self.check_keyup_event(event)
            elif event.type==pygame.MOUSEBUTTONDOWN:
                mouse_pos=pygame.mouse.get_pos()
                self.check_play_button(mouse_pos)
        #检测操作
    
    def check_keydown_event(self,event):
        if event.key==pygame.K_RIGHT:
            self.ship.moving_right=True
        elif event.key==pygame.K_LEFT:
            self.ship.moving_left=True
        elif event.key==pygame.K_ESCAPE:
            sys.exit()
        elif event.key==pygame.K_SPACE:
            self.fire_bullet()
        #检测按下操作
        

    def check_keyup_event(self,event):
        if event.key==pygame.K_RIGHT:
            self.ship.moving_right=False
        elif event.key==pygame.K_LEFT:
            self.ship.moving_left=False
        #检测抬起操作
    

    def update_screen(self):
        self.screen.fill(self.settings.bg_color)
        self.ship.blitme()
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.aliens.draw(self.screen)
        if not self.stats.game_active:
            self.play_button.draw_button()
        self.sb.show_score()
        pygame.display.flip() 
        #生成屏幕内容

    
    def fire_bullet(self):
        if len(self.bullets)<self.settings.bullets_allowed:    
            new_bullet=Bullet(self)
            self.bullets.add(new_bullet)
        #将一颗子弹加入待发射子弹编组
   

    def update_bullets(self):
        self.bullets.update()
        for bullet in self.bullets.copy():
            if bullet.rect.top<=0:
                self.bullets.remove(bullet)
        self.check_bullet_alien_collisions()
        #更新子弹编组元素
        

    def create_fleet(self):
        for row_number in range(4):
            for alien_number in range(6):
                self.create_alien(alien_number,row_number)
        

    def create_alien(self,alien_number,row_number):
        alien=Alien(self)
        alien_width=alien.rect.width
        alien_height=alien.rect.height
        alien.x=alien_width+2*alien_width*alien_number
        alien.rect.y=alien_height+2*alien_height*row_number
        alien.rect.x=alien.x
        self.aliens.add(alien)

    def update_aliens(self):
        self.aliens.update()
        self.check_fleet_edges()
        if pygame.sprite.spritecollideany(self.ship,self.aliens):
            self.ship_hit()
        self.check_alien_bottom()



    def check_fleet_edges(self):
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self.change_direction()
                break
    
    def change_direction(self):
        for alien in self.aliens.sprites():
            alien.rect.y+=self.settings.fleet_drop_speed
        self.settings.fleet_direction*=-1

    def check_bullet_alien_collisions(self):
        collisions=pygame.sprite.groupcollide(self.bullets,self.aliens,True,True)
        if collisions:
            for aliens in collisions.values():
                self.stats.score+=self.settings.alien_points*len(aliens)
                self.sb.prep_score()
                self.sb.check_high_score()
        if not self.aliens:
            self.bullets.empty()
            self.create_fleet()
            self.settings.increase_speed()
            self.stats.level+=1
            self.sb.prep_level()

    def ship_hit(self):
        if self.stats.ships_left>0:    
            self.stats.ships_left-=1
            self.sb.prep_ships()
            self.aliens.empty()
            self.bullets.empty()
            
            self.create_fleet()
            self.ship.center_ship()
            sleep(0.5)
        else:
            self.stats.game_active=False
            self.stats.ships_left=3
            pygame.mouse.set_visible(True)

    def check_alien_bottom(self):
        screen_rect=self.screen.get_rect()
        for alien in self.aliens.sprites():
            if alien.rect.bottom>=screen_rect.bottom:
                self.ship_hit()
                break

    def check_play_button(self,mouse_pos):
        button_clicked=self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.stats.game_active:
            self.settings.initialize_dynamic_settings()
            self.stats.reset_stats()
            self.stats.game_active=True
            self.aliens.empty()
            self.bullets.empty()
            self.create_fleet()
            self.ship.center_ship()
            self.sb.prep_level()
            self.sb.prep_score()
            self.sb.prep_ships()
            pygame.mouse.set_visible(False)

        

if __name__=="__main__":
    ai=AlienInvasion()
    ai.run_game()          