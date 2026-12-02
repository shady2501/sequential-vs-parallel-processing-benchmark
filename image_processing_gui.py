import os
import time
import threading
from tkinter import Tk, Label, Button, Canvas, PhotoImage, Frame
from PIL import Image, ImageTk
from concurrent.futures import ThreadPoolExecutor

# Define the image path and processed path
image_path = r"C:\Users\CHEDI\Desktop\resize\Pothole_Image_Data"
processed_path = os.path.join(image_path, 'processed_images')

# Ensure the processed_images directory exists
if not os.path.exists(processed_path):
    os.makedirs(processed_path)

class ImageProcessorApp:
    def __init__(self, master):
        self.master = master
        master.title("Image Processing GUI")

        self.label = Label(master, text="Image Processing in Progress...")
        self.label.pack()

        self.frame = Frame(master)
        self.frame.pack()

        self.canvas_sequential = Canvas(self.frame, width=400, height=400)
        self.canvas_sequential.pack(side="left")

        self.canvas_parallel = Canvas(self.frame, width=400, height=400)
        self.canvas_parallel.pack(side="right")

        self.process_button = Button(master, text="Start Processing", command=self.start_processing)
        self.process_button.pack()

        self.elapsed_time_label_sequential = Label(self.frame, text="Sequential processing time: N/A")
        self.elapsed_time_label_sequential.pack(side="left")

        self.elapsed_time_label_parallel = Label(self.frame, text="Parallel processing time: N/A")
        self.elapsed_time_label_parallel.pack(side="right")

        self.elapsed_time_label_difference = Label(master, text="Difference in processing time: N/A")
        self.elapsed_time_label_difference.pack()

    def start_processing(self):
        self.process_button.config(state="disabled")
        threading.Thread(target=self.process_images_sequentially).start()
        threading.Thread(target=self.process_images_parallel).start()

    def process_images_sequentially(self):
        start_time = time.time()

        dataset = [os.path.join(image_path, image) for image in os.listdir(image_path) if image.endswith(('png', 'jpg', 'jpeg'))]

        for image in dataset:
            self.process_image(image, self.canvas_sequential)
            self.master.update()

        end_time = time.time()
        self.elapsed_time_sequential = end_time - start_time
        self.elapsed_time_label_sequential.config(text=f"Sequential processing time: {self.elapsed_time_sequential:.2f} seconds")
        self.calculate_difference()

    def process_images_parallel(self):
        start_time = time.time()

        dataset = [os.path.join(image_path, image) for image in os.listdir(image_path) if image.endswith(('png', 'jpg', 'jpeg'))]

        with ThreadPoolExecutor() as executor:
            futures = [executor.submit(self.process_image, image, self.canvas_parallel) for image in dataset]

            for future in futures:
                try:
                    future.result()
                except Exception as e:
                    print(f"Error in thread: {e}")

        end_time = time.time()
        self.elapsed_time_parallel = end_time - start_time
        self.elapsed_time_label_parallel.config(text=f"Parallel processing time: {self.elapsed_time_parallel:.2f} seconds")
        self.calculate_difference()

    def calculate_difference(self):
        if hasattr(self, 'elapsed_time_sequential') and hasattr(self, 'elapsed_time_parallel'):
            difference = self.elapsed_time_sequential - self.elapsed_time_parallel
            self.elapsed_time_label_difference.config(text=f"Difference in processing time: {difference:.2f} seconds")

    def process_image(self, image_path, canvas):
        try:
            with Image.open(image_path) as img:
                img = img.resize((100, 100))
                processed_image_path = os.path.join(processed_path, os.path.basename(image_path))
                img.save(processed_image_path)
                
                tk_img = ImageTk.PhotoImage(img)
                canvas.create_image(200, 200, anchor="center", image=tk_img)
                canvas.image = tk_img

                print(f"Processed {image_path}")
        except Exception as e:
            print(f"Error processing {image_path}: {e}")

if __name__ == "__main__":
    root = Tk()
    app = ImageProcessorApp(root)
    root.mainloop()
