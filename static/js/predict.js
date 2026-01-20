// DOM Elements
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const startBtn = document.getElementById('startBtn');
const stopBtn = document.getElementById('stopBtn');
const activityLabel = document.getElementById('activityLabel');
const confidenceValue = document.getElementById('confidenceValue');
const confidenceBar = document.getElementById('confidenceBar');
const statusIndicator = document.getElementById('statusIndicator');
const statusText = document.getElementById('statusText');
const activityIcon = document.getElementById('activityIcon');
const predictionResult = document.getElementById('predictionResult');

// Activity labels
const ACTIVITIES = [
    'Walking',
    'Running',
    'Sitting',
    'Standing',
    'Laying',
    'Climbing Stairs',
    'Falling'
];

// Activity icons
const ACTIVITY_ICONS = {
    'Walking': 'bi-emoji-walk',
    'Running': 'bi-speedometer2',
    'Sitting': 'bi-emoji-sunglasses',
    'Standing': 'bi-person-standing',
    'Laying': 'bi-emoji-dizzy',
    'Climbing Stairs': 'bi-arrow-up-right-square',
    'Falling': 'bi-emoji-dizzy',
    'default': 'bi-question-circle'
};

let stream = null;
let isDetecting = false;
let animationId = null;
let detector = null;
let model = null;

// Initialize webcam
async function initWebcam() {
    try {
        stream = await navigator.mediaDevices.getUserMedia({
            video: { width: 640, height: 480 },
            audio: false
        });
        video.srcObject = stream;
        return new Promise((resolve) => {
            video.onloadedmetadata = () => {
                video.play();
                resolve(video);
            };
        });
    } catch (err) {
        console.error("Error accessing webcam:", err);
        alert("Could not access the webcam. Please ensure you've granted camera permissions.");
        throw err;
    }
}

// Load the pose detection model
async function loadPoseDetector() {
    try {
        await tf.setBackend('webgl');
        const model = poseDetection.SupportedModels.MoveNet;
        const detectorConfig = {
            modelType: poseDetection.movenet.modelType.SINGLEPOSE_LIGHTNING,
            enableSmoothing: true
        };
        return await poseDetection.createDetector(model, detectorConfig);
    } catch (error) {
        console.error('Error loading pose detector:', error);
        throw error;
    }
}

// Predict activity based on pose
async function predictActivity(pose) {
    try {
        // In a real application, you would use your trained model here
        // For demo purposes, we'll return a random activity
        const randomIndex = Math.floor(Math.random() * ACTIVITIES.length);
        const confidence = Math.random() * 30 + 70; // Random confidence between 70-100%
        
        return {
            activity: ACTIVITIES[randomIndex],
            confidence: confidence.toFixed(2)
        };
    } catch (error) {
        console.error('Error predicting activity:', error);
        return {
            activity: 'Unknown',
            confidence: 0
        };
    }
}

// Draw keypoints on canvas
function drawKeypoints(keypoints, minConfidence, ctx) {
    const radius = 4;
    ctx.fillStyle = 'aqua';
    
    keypoints.forEach(keypoint => {
        if (keypoint.score >= minConfidence) {
            const circle = new Path2D();
            circle.arc(keypoint.x, keypoint.y, radius, 0, 2 * Math.PI);
            ctx.fill(circle);
        }
    });
}

// Draw skeleton on canvas
function drawSkeleton(keypoints, minConfidence, ctx) {
    const adjacentKeyPoints = [
        // Torso
        [5, 6], [5, 11], [6, 12], [11, 12],
        // Left arm
        [5, 7], [7, 9],
        // Right arm
        [6, 8], [8, 10],
        // Left leg
        [11, 13], [13, 15],
        // Right leg
        [12, 14], [14, 16]
    ];
    
    ctx.strokeStyle = 'aqua';
    ctx.lineWidth = 2;
    
    adjacentKeyPoints.forEach(([i, j]) => {
        const kp1 = keypoints[i];
        const kp2 = keypoints[j];
        
        if (kp1.score >= minConfidence && kp2.score >= minConfidence) {
            ctx.beginPath();
            ctx.moveTo(kp1.x, kp1.y);
            ctx.lineTo(kp2.x, kp2.y);
            ctx.stroke();
        }
    });
}

// Update activity display
function updateActivityDisplay(activity, confidence) {
    // Update activity label
    activityLabel.textContent = activity;
    
    // Update confidence value and progress bar
    confidenceValue.textContent = `${confidence}%`;
    confidenceBar.style.width = `${confidence}%`;
    
    // Update activity icon
    const iconClass = ACTIVITY_ICONS[activity] || ACTIVITY_ICONS['default'];
    activityIcon.className = `bi ${iconClass}`;
    
    // Update status
    statusIndicator.classList.add('status-active');
    statusText.textContent = 'Activity detected';
    statusText.className = 'text-success';
}

// Process video frames
async function detectPose() {
    if (!isDetecting) return;
    
    try {
        // Get pose estimation
        const poses = await detector.estimatePoses(video);
        
        // Clear canvas
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        // Draw video frame
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        if (poses.length > 0 && poses[0].keypoints) {
            const pose = poses[0];
            
            // Draw keypoints and skeleton
            drawKeypoints(pose.keypoints, 0.3, ctx);
            drawSkeleton(pose.keypoints, 0.3, ctx);
            
            // Predict activity
            const { activity, confidence } = await predictActivity(pose);
            updateActivityDisplay(activity, confidence);
        } else {
            // No pose detected
            statusText.textContent = 'No person detected';
            statusText.className = 'text-warning';
            statusIndicator.classList.remove('status-active');
        }
    } catch (error) {
        console.error('Error detecting pose:', error);
        statusText.textContent = 'Error detecting pose';
        statusText.className = 'text-danger';
        statusIndicator.classList.remove('status-active');
    }
    
    // Continue detection loop
    if (isDetecting) {
        animationId = requestAnimationFrame(detectPose);
    }
}

// Start detection
async function startDetection() {
    if (isDetecting) return;
    
    try {
        // Show loading state
        startBtn.disabled = true;
        statusText.textContent = 'Initializing...';
        statusText.className = 'text-info';
        
        // Initialize models
        if (!detector) {
            detector = await loadPoseDetector();
        }
        
        // Initialize webcam
        await initWebcam();
        
        // Set canvas dimensions
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        
        // Start detection
        isDetecting = true;
        stopBtn.disabled = false;
        predictionResult.style.display = 'block';
        statusText.textContent = 'Detecting activity...';
        
        // Start detection loop
        detectPose();
    } catch (error) {
        console.error('Error starting detection:', error);
        alert('Failed to start detection. Please check the console for details.');
        stopDetection();
    } finally {
        startBtn.disabled = false;
    }
}

// Stop detection
function stopDetection() {
    isDetecting = false;
    
    // Cancel animation frame
    if (animationId) {
        cancelAnimationFrame(animationId);
        animationId = null;
    }
    
    // Stop webcam stream
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        video.srcObject = null;
        stream = null;
    }
    
    // Update UI
    startBtn.disabled = false;
    stopBtn.disabled = true;
    statusText.textContent = 'Detection stopped';
    statusText.className = 'text-muted';
    statusIndicator.classList.remove('status-active');
}

// Initialize the application
async function init() {
    try {
        // Set up event listeners
        startBtn.addEventListener('click', startDetection);
        stopBtn.addEventListener('click', stopDetection);
        
        // Clean up on page unload
        window.addEventListener('beforeunload', stopDetection);
        
        console.log('Application initialized successfully');
    } catch (error) {
        console.error('Error initializing application:', error);
        alert('Failed to initialize the application. Please check the console for details.');
    }
}

// Start the application when the page loads
document.addEventListener('DOMContentLoaded', init);

// Initialize webcam
async function initWebcam() {
    try {
        stream = await navigator.mediaDevices.getUserMedia({
            video: { width: 640, height: 480 },
            audio: false
        });
        video.srcObject = stream;
        return new Promise((resolve) => {
            video.onloadedmetadata = () => {
                video.play();
                resolve(video);
            };
        });
    } catch (err) {
        console.error("Error accessing webcam:", err);
        alert("Could not access the webcam. Please ensure you've granted camera permissions.");
        throw err;
    }
}

// Load the pose detection model
async function loadPoseDetector() {
    try {
        await tf.setBackend('webgl');
        const model = poseDetection.SupportedModels.MoveNet;
        const detectorConfig = {
            modelType: poseDetection.movenet.modelType.SINGLEPOSE_LIGHTNING,
            enableSmoothing: true
        };
        return await poseDetection.createDetector(model, detectorConfig);
    } catch (error) {
        console.error('Error loading pose detector:', error);
        throw error;
    }
}

// Predict activity based on pose
async function predictActivity(pose) {
    try {
        // Process pose data
        const input = tf.tensor2d([processPose(pose)]);
        
        // Make prediction
        const prediction = await model.predict(input).data();
        input.dispose();
        
        // Get the highest probability activity
        const maxIndex = prediction.indexOf(Math.max(...prediction));
        const confidence = (prediction[maxIndex] * 100).toFixed(2);
        
        return {
            activity: ACTIVITIES[maxIndex],
            confidence: confidence,
            keypoints: pose.keypoints
        };
    } catch (error) {
        console.error('Error predicting activity:', error);
        return {
            activity: 'Unknown',
            confidence: 0,
            keypoints: []
        };
    }
}

// Draw keypoints on canvas
function drawKeypoints(keypoints, minConfidence, ctx) {
    const radius = 4;
    ctx.fillStyle = 'aqua';
    
    keypoints.forEach(keypoint => {
        if (keypoint.score >= minConfidence) {
            const circle = new Path2D();
            circle.arc(keypoint.x, keypoint.y, radius, 0, 2 * Math.PI);
            ctx.fill(circle);
        }
    });
}

// Draw skeleton on canvas
function drawSkeleton(keypoints, minConfidence, ctx) {
    const adjacentKeyPoints = [
        // Torso
        [5, 6], [5, 11], [6, 12], [11, 12],
        // Left arm
        [5, 7], [7, 9],
        // Right arm
        [6, 8], [8, 10],
        // Left leg
        [11, 13], [13, 15],
        // Right leg
        [12, 14], [14, 16]
    ];
    
    ctx.strokeStyle = 'aqua';
    ctx.lineWidth = 2;
    
    adjacentKeyPoints.forEach(([i, j]) => {
        const kp1 = keypoints[i];
        const kp2 = keypoints[j];
        
        if (kp1.score >= minConfidence && kp2.score >= minConfidence) {
            ctx.beginPath();
            ctx.moveTo(kp1.x, kp1.y);
            ctx.lineTo(kp2.x, kp2.y);
            ctx.stroke();
        }
    });
}

// Process video frames
async function detectPose() {
    if (!isDetecting) return;
    
    try {
        // Get pose estimation
        const poses = await detector.estimatePoses(video);
        
        // Clear canvas
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        // Draw video frame
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        if (poses.length > 0) {
            const pose = poses[0];
            
            // Draw keypoints and skeleton
            drawKeypoints(pose.keypoints, 0.3, ctx);
            drawSkeleton(pose.keypoints, 0.3, ctx);
            
            // Predict activity
            const prediction = await predictActivity(pose);
            
            // Update UI
            activityLabel.textContent = prediction.activity;
            confidenceSpan.textContent = prediction.confidence;
            predictionResult.style.display = 'block';
        }
    } catch (error) {
        console.error('Error detecting pose:', error);
    }
    
    // Continue detection loop
    if (isDetecting) {
        animationId = requestAnimationFrame(detectPose);
    }
}

// Start detection
async function startDetection() {
    if (isDetecting) return;
    
    try {
        // Initialize models
        if (!detector) detector = await loadPoseDetector();
        if (!model) model = await loadModel();
        
        await initWebcam();
        isDetecting = true;
        startBtn.disabled = true;
        stopBtn.disabled = false;
        predictionResult.style.display = 'none';
        
        // Start detection loop
        detectPose();
    } catch (error) {
        console.error("Error starting detection:", error);
        alert("Failed to start detection. Please check the console for details.");
        stopDetection();
    }
}

// Stop detection
function stopDetection() {
    isDetecting = false;
    if (animationId) {
        cancelAnimationFrame(animationId);
        animationId = null;
    }
    
    // Stop webcam stream
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        video.srcObject = null;
        stream = null;
    }
    
    startBtn.disabled = false;
    stopBtn.disabled = true;
}

// Initialize the application
async function init() {
    try {
        // Load models when the page loads
        detector = await loadPoseDetector();
        model = await loadModel();
        
        // Set up event listeners
        startBtn.addEventListener('click', startDetection);
        stopBtn.addEventListener('click', stopDetection);
        
        // Clean up on page unload
        window.addEventListener('beforeunload', stopDetection);
        
        console.log('Application initialized successfully');
    } catch (error) {
        console.error('Error initializing application:', error);
        alert('Failed to initialize the application. Please check the console for details.');
    }
}

// Start the application when the page loads
document.addEventListener('DOMContentLoaded', init);
