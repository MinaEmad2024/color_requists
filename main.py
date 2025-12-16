import os, argparse
from flask import Flask, render_template, flash, request, redirect, url_for
from flask_bootstrap import Bootstrap5
from werkzeug.utils import secure_filename
from datetime import datetime as dt
import cv2
from PIL import Image
import pandas as pd


global colors
parser = argparse.ArgumentParser()
parser.add_argument('--image', type=str, help='path to image')
parser.add_argument('--colors', type=str, help='colors csvfile')
args = parser.parse_args()


UPLOAD_FOLDER = 'static/uploads/'
# Upload directory
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif'}

app = Flask(__name__, static_folder = "static")

# APP CONFIGURATIONS
app.config['SECRET_KEY']= '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
Bootstrap5(app)

###############################################image analysis section #################################################
def resize_image(width, height, threshold):
    """
    Function takes in an image's original dimensions and returns the 
    new width and height while maintaining its aspect ratio where 
    both are below the threshold. Purpose is to reduce runtime and 
    not distort the original image too much. 
    
    Parameters
    ----------
    width : int
        original width of image
    height : int 
        original height of image
    threshold : int
        max dimension size for both width and height
    """
    if (width > threshold) or (height > threshold):
        max_dim = max(width, height)
        if height == max_dim:
            new_width = int((width * threshold) / height)
            new_height = threshold
        if width == max_dim:
            new_height = int((height * threshold) / width)
            new_width = threshold
        return new_width, new_height
    else: return width, height


def detect_colors(image_path):
    """
    Function returns colors detected in image. 
    
    Parameters
    ----------
    image_path : str
        path to imagefile for detection
        
    Return
    ------
    sorted list of tuples (color, total number detections) 
    """
    # Read image
    image = Image.open(image_path)
    
    # Convert image into RGB
    image = image.convert('RGB')
    # Get width and height of image
    width, height = image.size
    print(f'Original dimensions: {width} x {height}')
    
    # Resize image to improve runtime
    width, height = resize_image(width, height, threshold=100)
    print(f'New dimensions: {width} x {height}')
    image = image.resize((width, height))
 
    # Iterate through each pixel
    detected_colors = {} # hash-map
    for x in range(0, width):
        for y in range(0, height):
            # r,g,b value of pixel
            r, g, b = image.getpixel((x, y))
            rgb = f'{r}:{g}:{b}'
            if rgb in detected_colors:
                detected_colors[rgb] += 1
            else: 
                detected_colors[rgb] = 1
 
    # Sort colors from most common to least common
    detected_colors = sorted(detected_colors.items(), key=lambda x:x[1], reverse=True)
    return detected_colors

def get_color_codes(detected_colors):
    global scheme
    scheme=[]
    """ 
    Function finds the best matches between detected color codes 
    and source color codes from: https://www.colorhexa.com
    Parameters
    ---------
    detected_colors : list
        list of detected colors in image
    color_codes : list
        list of best matches
    """
    
    # color_codes = []
    for idx,detected_color in enumerate(detected_colors):
        detected_color = detected_color[0].split(':')
        # print(detected_color)
        for x in detected_colors:
            r = int(detected_color[0])
            g = int(detected_color[1])
            b = int(detected_color[2])
            single = (r, g, b)
            if single not in scheme :
                scheme.append(single)
    
    print(len(scheme))
    print(scheme)
    return scheme

        # # Calculate absolute differences
        # color_map = []
        # for idx,row in colors.iterrows():
        #     r = abs(int(detected_color[0]) - row['R'])
        #     g = abs(int(detected_color[1]) - row['G'])
        #     b = abs(int(detected_color[2]) - row['B'])
    
        #     # Query row values
        #     color = row['color'], 
        #     code = row['code'].replace('#', '')
    
        #     # Map results
        #     color_map.append({
        #                         'color':color, 
        #                         'code':code,
        #                         'distance':sum([r,g,b])
        #                     })
        
        # # Get best match (shortest distance)
        # best_match = min(color_map, key=lambda x:x['distance'])
        
        # # Get color code
        # color_code = best_match['code']
        # if color_code not in color_codes:
        #     color_codes.append(color_code)
    # print(len(scheme))
    # print(scheme)
    # return color_codes


# def get_association(color_codes):
#     """
#     Function returns color name associated w/ detected color codes.
#     Parameters
#     ----------
#     color_codes : list
#         list of detected color codes in image
#     Return
#     ------
#     res : list
#         list of color names associated with respective color codes
#     """
    
#     res = []
#     for color_code in color_codes:
#         colorfile = os.path.join('colors', color_code + '.png')
#         # Query color name associated with color code
#         colorname = colors[colors['code'] == f'#{color_code}']
#         # color_name = ['color'].values[0]
#         # Append results...
#         res.append(color_code) #({
#         #             #    'color name':color_name, 
#         #             #    'color code':f'#{color_code}'
#         #            })
    
#     # Generate pandas dataframe
#     # if len(res) == 0: return []
#     # elif len(res) == 1: res = pd.DataFrame(res, index=[0])
#     # else: res = pd.DataFrame(res, index=None)
#     return res

################################################ Web app section #######################################################
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/', methods=['GET', 'POST'])
def upload_file():
    global colors
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(url_for('add.html'))
        file = request.files['file']
        # If the user does not select a file, the browser submits an
        # empty file without a filename.
        if file.filename == '':
            flash('No selected file')
            return redirect(url_for('add.html'))
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Save the uploaded file as name of current time
            dt_now = dt.now().strftime("%Y%m%d%H%M%S%f")
            filename = dt_now + ".jpg"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            # PATH to static files
            img_dir = "./static/uploads/"
            path = img_dir + filename
            
            
            #Import picture date
            # img = cv2.imread(path)
            # print(img)
            image = args.image
            colors = args.colors

            # Read in colors csvfile
            colors = pd.read_csv('colors.csv')	

            # Detect all colors in image
            print(f'Detecting colors for {path}...')
            detected_colors = detect_colors(path)

            # I've noticed that not every consecutive pixel is a different color (only slight variations)
            # So I recommend splicing up detected_colors to improve run time
            color_codes = get_color_codes(detected_colors[0::10])
            # print(f'Total unique colors found in image: {len(color_codes)}')

            # Return best matches (color name, color code) 
            # Reminder: The topmost color is the dominant color in image.
            # res = get_association(color_codes)
            # print(res)
            # print(color_codes)
        return render_template('palette.html', path=path, colorX=scheme)
        # return redirect(url_for('palette',filename=dt_now))



# @app.route('/palette/<filename>')
# def palette(filename):
#         img_dir = "./static/uploads/"
#         img_path = img_dir+ filename+ ".jpg"
#         return render_template('palette.html',img_path=img_path)


if __name__ == '__main__':
    app.run(debug=True)
