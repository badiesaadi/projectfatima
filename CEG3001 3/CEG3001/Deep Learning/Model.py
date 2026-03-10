import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
from tensorflow.keras.optimizers import Adam

class Model:

    def __init__(self, num_states, num_actions, lr=0.001):
        model = Sequential()
        model.add(Dense(400, input_dim=num_states, activation='relu'))
        model.add(Dense(400, activation='relu'))
        model.add(Dense(num_actions, activation='linear'))

        model.compile(loss='mse', optimizer=Adam(learning_rate=lr))
        self.model = model
    
    def get_weights(self):
        return self.model.get_weights()
    
    def set_weights(self, weights):
        self.model.set_weights(weights)
    
    def predict(self, state):
        return self.model.predict(state, verbose=0)
    
    def fit(self, x_batch, y_batch, batch_size=32, epochs=1, verbose=0):
        self.model.fit(x_batch, y_batch,
                       batch_size=batch_size,
                       epochs=epochs,
                       verbose=verbose)
    
    def save(self, filename):
        self.model.save(filename)
