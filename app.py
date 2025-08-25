from flask import Flask, render_template, request
import pickle
import telepot
dikshitha = telepot.Bot('7888023627:AAHo9zb225qXrMTd2RlN_5x4jRH3DvdqhiU')      #bot token
ch_id="548172926"
model = pickle.load(open('Naive_Bayes.pkl', 'rb'))

import cv2
import numpy as np
        
# Create Local Binary Patterns Histograms for face recognization
# recognizer = cv2.face.createLBPHFaceRecognizer()
recognizer = cv2.face_LBPHFaceRecognizer.create()
# recognizer = cv2.face.LBPHFaceRecognizer_create()

# Load the trained mode
recognizer.read('FACE_RECOGNITION/trainer/trainer.yml')

# Load prebuilt model for Frontal Face
cascadePath = "FACE_RECOGNITION/haarcascade_frontalface_default.xml"

# Create classifier from prebuilt model
faceCascade = cv2.CascadeClassifier(cascadePath)

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/pred', methods=['GET', 'POST'])
def pred():
    if request.method == 'POST':
        Data=[]
        for i in request.form.listvalues():
            for ii in i:
                Data.append(ii)
        print(Data)
        import random
        a=[]
        for i in range(0,28):
            a.append('{:.4f}'.format(random.uniform(0.0, 1.5)))
        return render_template('home.html', a=a)
    return render_template('index.html')

import random
from ran import generate_features
@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if request.method == 'POST':
        amount = float(request.form['Amount'])  # only one form field
        v_values = generate_features()  # returns 27 synthetic values
        v_values.append(round(random.uniform(0.0, 1.5), 4))  # add V28
        time =  round(random.uniform(-1.0, 2.5), 4)
        Data = [time] + v_values + [amount]
        print(Data)
        out = model.predict([Data])
        print(out)
        output=''
        if out[0] == 1 or Data[0] <= 110:     #Data[0] <= 110 forces fraud transaction
            output='Fraud Trancaction'
            num = random.randint(1111, 9999)
            dikshitha.sendMessage(ch_id, str(num))
            with open('file.txt', 'w') as f:
                f.write(str(num))
                f.close()
            return render_template('validation.html', msg = output, otp=num )
        else:
            output='Normal'
            return render_template('validation.html', msg = output)
        print(output)
        
    return render_template('index.html')

@app.route('/verification', methods=['GET', 'POST'])
def verification():        
    if request.method == 'POST':
        OTP = int(request.form['OTP'])
        print(OTP)
        with open('file.txt', 'r') as f:
            OTP1 =  f.read()
            f.close()

        print(OTP1)
        OTP1 = int(OTP1)
        
        if OTP == OTP1:
            # Initialize and start the video frame capture
            cam = cv2.VideoCapture(0)
            # global count,count1,count2
            count = 0
            count1 = 0
            count2 = 0
            while True:

                    # Read the video frame
                    ret, im =cam.read()

                    # Convert the captured frame into grayscale
                    gray = cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)

                    # Get all face from the video frame
                    faces = faceCascade.detectMultiScale(gray, 1.2,5)

                    # For each face in faces
                    for(x,y,w,h) in faces:           #x,y,w,h top left x,y cordinates w-width, h-height
                        count += 1
                        # Recognize the face belongs to which ID
                        Id,i = recognizer.predict(gray[y:y+h,x:x+w])         #[y:y+h,x:x+w] slices just the face
                        #id = int(os.path.split(imagePath)[-1].split(".")[1])
                        
                        print(i)
                        Id1=''
                        # Check the ID if exist
                        if i < 70:
                            count1 += 1
                            if Id == 1 :
                                Id1 = "Dikshitha"
                                print(Id1)
                            if Id == 2 :
                                Id1 = "Likitha"
                                print(Id1)
                            if Id == 3 :
                                Id1 = "abc1"
                                print(Id1)
                            if Id == 4 :
                                Id1 = "abc3"
                                print(Id1) 
                        else:
                            count2 += 1
                            Id1 = "unknown"
                            print(Id1)
                            
                        
                        # Put text describe who is in the picture
                        cv2.rectangle(im, (x-22,y-90), (x+w+22, y-22), (0,255,0), -1)
                        cv2.putText(im, str(Id1), (x,y-40), cv2.FONT_HERSHEY_SIMPLEX, 2, (255,255,255), 3)
                        if Id1 == "unknown":
                            cv2.imwrite("out.jpg",im)
                    # Display the video frame with the bounded rectangle
                    cv2.imshow('im',im)
                    # If 'q' is pressed, close program
                    if count > 100 or cv2.waitKey(1) & 0xFF == ord('q'): #to quit after checking 100 images or on pressing q
                        break
                       
            cam.release()
            # Close all windows
            cv2.destroyAllWindows()

            if count1 > count2:
                return render_template('validation.html', msg1='face authenticated and transaction Successfull')
            else:
                
                dikshitha.sendPhoto(ch_id,photo=open("out.jpg","rb"))
                return render_template('index.html', msg2='face recognition failed')
        else:
            return render_template('index.html', msg2='Entered wrong otp')
        
    return render_template('index.html')

@app.route('/setup')
def setup():
    return render_template('face_capture_train.html')

import sys
@app.route('/capture', methods=['POST'])
def capture():
    user_id = request.form.get('user_id')
    if not user_id or not user_id.isdigit():
        return "❌ Invalid User ID"

    user_id = int(user_id)
    dataset_path = 'FACE_RECOGNITION/dataset'
    os.makedirs(dataset_path, exist_ok=True)

    # Remove existing images for this user
    for file in os.listdir(dataset_path):
        if file.startswith(f"User.{user_id}."):
            os.remove(os.path.join(dataset_path, file))    #construct entire path of image to be removed

    cam = cv2.VideoCapture(0)
    detector = cv2.CascadeClassifier('FACE_RECOGNITION/haarcascade_frontalface_default.xml')
    count = 0

    while True:
        ret, img = cam.read()
        if not ret:
            break
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = detector.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:       
            count += 1
            filename = f"{dataset_path}/User.{user_id}.{count}.jpg"
            cv2.imwrite(filename, gray[y:y+h, x:x+w])
            cv2.rectangle(img, (x, y), (x+w, y+h), (255, 0, 0), 2)   #parameters(top-left, bottom-right, color, thickness) of rectangle

        cv2.imshow('Face Capture', img)
        if cv2.waitKey(1) & 0xFF == ord('q') or count >= 100:
            break

    cam.release()
    cv2.destroyAllWindows()

    return f"✅ Face data captured for user {user_id}. Total images: {count}"

import cv2, os
import numpy as np
from PIL import Image

@app.route('/train', methods=['POST'])
def train():
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        detector = cv2.CascadeClassifier("FACE_RECOGNITION/haarcascade_frontalface_default.xml")
        def getImagesAndLabels(path):
            imagePaths = [os.path.join(path,f) for f in os.listdir(path)] 
            faceSamples=[]
            ids = []
            for imagePath in imagePaths:
                PIL_img = Image.open(imagePath).convert('L')   # L mode in PIL converts images to 8-bit pixels, black and white
                img_numpy = np.array(PIL_img,'uint8')          # uint8 prefered data type for b/w img (unsigned 8-bit integer(0-255))
                id = int(os.path.split(imagePath)[-1].split(".")[1])
                print(id)
                faces = detector.detectMultiScale(img_numpy)
                for (x,y,w,h) in faces:
                    faceSamples.append(img_numpy[y:y+h,x:x+w])
                    ids.append(id)
            return faceSamples,ids

        # Get the faces and IDs
        faces, ids = getImagesAndLabels('FACE_RECOGNITION/dataset')
        if not faces:
            return "❌ No faces found in dataset. Make sure images are present and valid."


        # Train the model using the faces and IDs
        recognizer.train(faces, np.array(ids))

        os.makedirs("FACE_RECOGNITION/trainer", exist_ok=True)
        # Save the model into trainer.yml
        recognizer.write('FACE_RECOGNITION/trainer/trainer.yml')

        print("Training completed and model saved to FACE_RECOGNITION/trainer/trainer.yml")
        return "Model training completed."
    except Exception as e:
        return f"Error: {e}"
    
if __name__ == "__main__":
    app.run(debug=True)
