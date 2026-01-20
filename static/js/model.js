// Process pose keypoints for the model
function processPose(pose) {
    // Extract x,y coordinates from keypoints
    const keypoints = pose.keypoints.map(kp => [
        kp.x / 640,  // Normalize x coordinate (assuming 640x480 video)
        kp.y / 480,  // Normalize y coordinate
        kp.score     // Include confidence score
    ]);
    
    // Flatten the array and ensure we have exactly 51 values (17 keypoints * 3 values each)
    const flat = keypoints.flat();
    while (flat.length < 51) flat.push(0);  // Pad with zeros if needed
    return flat.slice(0, 51);  // Ensure we don't exceed 51 values
}

// Load the activity classification model
async function loadModel() {
    try {
        // In a real application, you would load a pre-trained model here
        // For example:
        // return await tf.loadLayersModel('models/activity-model/model.json');
        
        // For demo purposes, we'll create a simple model
        const model = tf.sequential();
        
        // Input layer - 51 features (17 keypoints * 3 values each: x, y, score)
        model.add(tf.layers.dense({
            units: 32,
            activation: 'relu',
            inputShape: [51]
        }));
        
        // Hidden layers
        model.add(tf.layers.dropout({ rate: 0.2 }));
        model.add(tf.layers.dense({ units: 16, activation: 'relu' }));
        
        // Output layer - 7 possible activities
        model.add(tf.layers.dense({
            units: 7,
            activation: 'softmax'
        }));
        
        // Compile the model
        model.compile({
            optimizer: tf.train.adam(0.001),
            loss: 'categoricalCrossentropy',
            metrics: ['accuracy']
        });
        
        console.log('Model created successfully');
        return model;
        
    } catch (error) {
        console.error('Error creating model:', error);
        throw error;
    }
}

// Initialize the model and make it globally available
let model = null;

async function initializeModel() {
    if (!model) {
        model = await loadModel();
        console.log('Model initialized');
    }
    return model;
}

// Predict activity from pose data
async function predictActivity(pose) {
    try {
        if (!model) {
            await initializeModel();
        }
        
        // Process the pose data
        const input = tf.tensor2d([processPose(pose)]);
        
        // Make prediction
        const prediction = await model.predict(input).data();
        input.dispose();
        
        // Get the highest probability activity
        const maxIndex = prediction.indexOf(Math.max(...prediction));
        const confidence = (prediction[maxIndex] * 100).toFixed(2);
        
        return {
            activity: [
                'Walking',
                'Running',
                'Sitting',
                'Standing',
                'Laying',
                'Climbing Stairs',
                'Falling'
            ][maxIndex],
            confidence: parseFloat(confidence)
        };
        
    } catch (error) {
        console.error('Error predicting activity:', error);
        return {
            activity: 'Unknown',
            confidence: 0
        };
    }
}

export { initializeModel, predictActivity, processPose };
