def initialize_sounds():
#     pygame.mixer.init()
#     sounds = {
#         'eat': pygame.mixer.Sound('eat.mp3'),
#         'death': pygame.mixer.Sound('crash.mp3'),
#         'background': pygame.mixer.Sound('game_music.mp3')
#     }
#     for sound_name, sound_file in sounds.items():
#         try:
#             sound_file.get_length()
#         except:
#             print(f"Sound '{sound_name}' tidak tersedia. Membuat sound default.")
#             create_default_sound(sound_name)
#             sounds[sound_name] = pygame.mixer.Sound(f'sounds/{sound_name}.mp3')
    
#     sounds['background'].set_volume(0.5)