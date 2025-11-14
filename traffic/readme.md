# Explanation

## Results (with same model architecture)
- Converting color channel + scaling 0-1 : 0.9657
- Not converting color channel + scaling 0-1: 0.9647
--> No difference in color channel layout
- Not scaling 0-1: 0.9590

## OpenCV
- using cv2.resize instead of numpy.resize makes a huge difference, we want to interpolate the data between pixels and not just fill it in\
--> Keras offers these methods as a preprocessing layer in the model, probably smarter to do it with the Keras API
- Converting the color channels (BGR to RGB): no effect at all (as expected)
- Scaling the pixel value: not scaling the pixel values to a range from 0-1 surprisingly doesn't really affect the performance of the final network! Though still standard practice to scale to 0-1 as allows maybe for faster learning and less saturation!

## Model
- Sequential model with:
    - Convolutional layer
    - Max & Average Pooling
    - Dense Layers (Dropout rate 0.2, RELU)
    - optimizer: Adam
    - loss: categorical_crossentropy
    - metric: categorical_accuracy
- using just 1 convolutioanl layer and 1 pooling layer: similar accuracy as 2 convolutional layers and 2 pooling layers
- using 1 hidden layer: similar result as 2 hidden layers
- using 1 hidden layer with 32 instead of 128 Neurons: Accuracy dropping