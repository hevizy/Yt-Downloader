from pytubefix import YouTube
from pytubefix.cli import on_progress
import ffmpeg
import os

class Downloader:
    path = "E:\\Projects\\YtDownloader\\console\\video"

    def __init__(self, output_path=None):
        self.path = output_path if output_path is not None else Downloader.path
        
        self.video_filename = "temp_video.mp4"
        self.audio_filename = "temp_audio.mp3"

        self.video_path = os.path.join(self.path, self.video_filename)
        self.audio_path = os.path.join(self.path, self.audio_filename)
        
        self.final_path = None


    def getVideoByLink(self):
        link = input("Введите ссылку на видео: ")
    
        self.video = YouTube(link, on_progress_callback=on_progress)

        safe_title = "".join(c for c in self.video.title if c.isalnum() or c in (' ', '.', '_')).rstrip()
        self.final_filename = f"{safe_title}.mp4"
        self.final_path = os.path.join(self.path, self.final_filename)

        print(f"Видео: {self.video.title}")


    def availableResolution(self):
        available_resolution = set()

        for s in self.video.streams:
            res = s.resolution

            if res is not None and res != '':
                available_resolution.add(res)

        def sort_key(resolution):
            return int(resolution[:-1])
        
        available_resolution = sorted( list(available_resolution), key=sort_key)
        return available_resolution


    def getResolution(self):
        resolution = self.availableResolution()

        try:
            for i, res in enumerate(resolution):
                print(f"{i+1}. {res}")

            index = int(input("Выберите разрешение: ")) - 1

            if index not in range(len(resolution)):
                raise Exception("Разрешение выбрано некорректно")
            
        except Exception as err:
            print(err)

        return str(resolution[index])


    def getVideo(self, resolution):
        print(f"\nЗагрузка видео ({resolution})...")

        video_stream = self.video.streams.filter(res=resolution, progressive=False).first()
        if not video_stream:
            video_stream = self.video.streams.get_by_resolution(resolution)
        
        if not video_stream:
            raise Exception("Видео с таким разрешением не доступно")
        
        size = video_stream.filesize or video_stream.filesize_approx
        print(f"Размер видео: {round(size / (1024 * 1024), 2)} MB")
        
        video_stream.download(output_path=self.path, filename=self.video_filename)
        print(f"\nВидео сохранено в: {self.video_path}")
    

    def getAudio(self):
        print("\nЗагрузка аудио...")

        audio_stream = self.video.streams.filter(only_audio=True).order_by("abr").desc().first()
        if not audio_stream:
            raise Exception("Не найден аудиопоток")
        
        size = audio_stream.filesize or audio_stream.filesize_approx
        print(f"Размер аудио: {round(size / (1024 * 1024), 2)} MB")
        
        audio_stream.download(output_path=self.path, filename=self.audio_filename)
        print(f"\nАудио сохранено в: {self.audio_path}")


    def downloadVideo(self, showStream=False):
        resolution = self.getResolution()

        if showStream:
            for stream in self.video.streams:
                print(stream)

        try:
            self.getVideo(resolution)
            self.getAudio()
            print("Объединение видео и аудио....")

            video_input = ffmpeg.input(self.video_path)
            audio_input = ffmpeg.input(self.audio_path)

            ffmpeg.output(
                video_input,
                audio_input,
                self.final_path,
                vcodec='copy',
                acodec='aac',
                loglevel='error'
            ).overwrite_output().run()

            print(f"ФАЙЛ успешно объединен в: {self.final_path}")
            print(f"\n\n{self.video.title} загружено")

        except Exception as e:
            print(f"ПРОИЗОШЛА ОШИБКА: {e}")

        finally:
            print("Очистка временных файлов....")
            for temp in [self.video_path, self.audio_path]:
                try:
                    if os.path.exists(temp):
                        os.remove(temp)
                        print(f"Файл {temp} удален")
                except Exception as e:
                    print(f"Не удалось удалить {temp}: {e}")



obj = Downloader("E:\\Other\\ОффлайнВидео")
obj.getVideoByLink()
obj.downloadVideo()

